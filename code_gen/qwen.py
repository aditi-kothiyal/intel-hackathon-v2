import os
import warnings
from pathlib import Path

# Suppress warnings
warnings.filterwarnings("ignore")

from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-1.5B-Instruct"

print(f"Loading model: {model_name}")
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)
print("✓ Model loaded")

# Load prompt template
prompt_file = Path(__file__).parent / "prompts" / "code_prompt.txt"
with open(prompt_file, 'r', encoding='utf-8') as f:
    prompt_template = f.read()

print(f"✓ Prompt template loaded from: {prompt_file}")

# Load BRD file
brd_file = Path(__file__).parent.parent / "brd_gen" / "brd" / "poc2_BRD.md"
with open(brd_file, 'r', encoding='utf-8') as f:
    brd_content = f.read()

print(f"✓ BRD loaded from: {brd_file}")

# Replace placeholder with BRD content
prompt = prompt_template.replace("[SRS GOES HERE]", brd_content)

print("✓ Prompt prepared with BRD content")

messages = [
    {"role": "system", "content": "You are an expert software architect. Generate production-ready, complete code with no placeholders."},
    {"role": "user", "content": prompt}
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)

print("✓ Generating code... (this may take a moment)")

generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=2048
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]

# Save output
output_dir = Path(__file__).parent / "code"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "poc2_GENERATED_CODE.txt"
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(response)

print(f"\n✓ Generated code saved to: {output_file}")
print("\n" + "="*80)
print("GENERATED CODE:")
print("="*80)
print(response)