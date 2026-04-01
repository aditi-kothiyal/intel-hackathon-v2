import os
import warnings
import json
from pathlib import Path

# Suppress warnings
warnings.filterwarnings("ignore")
#os.environ["TOKENIZERS_PARALLELISM"] = "false"

from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-1.5B-Instruct"
#model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

print(f"Loading model: {model_name}")
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)
print("✓ Model loaded")

# Load POC data from knowledge_base
poc_file = Path(__file__).parent.parent / "knowledge_base" / "poc_files" / "poc2.json"
with open(poc_file, 'r', encoding='utf-8') as f:
    poc_data = json.load(f)

print(f"✓ POC data loaded from: {poc_file}")

# Load prompts from file
prompt_file = Path(__file__).parent.parent / "brd_gen" /"prompts"/ "srs_prompt.txt"
                                            
with open(prompt_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Extract system and user prompts
lines = content.split('\n')
system_prompt_lines = []
user_prompt_lines = []
current_section = None

for line in lines:
    if "SYSTEM PROMPT" in line:
        current_section = "system"
    elif "USER PROMPT" in line:
        current_section = "user"
    elif current_section == "system" and line.strip() and not line.startswith("="):
        system_prompt_lines.append(line)
    elif current_section == "user" and line.strip() and not line.startswith("="):
        user_prompt_lines.append(line)

system_prompt = "\n".join(system_prompt_lines).strip()
user_prompt_template = "\n".join(user_prompt_lines).strip()

# Format user prompt with POC data
user_prompt = user_prompt_template.format(
    title=poc_data.get("title", ""),
    description=poc_data.get("description", ""),
    problem=poc_data.get("problem", ""),
    outcome=poc_data.get("outcome", ""),
    language=poc_data.get("language", ""),
    approach=poc_data.get("approach", ""),
    stack=poc_data.get("stack", ""),
    complexity=poc_data.get("complexity", ""),
    dev_count=poc_data.get("dev_count", "1"),
    skills=", ".join(poc_data.get("skills", [])),
    timeline=poc_data.get("timeline", ""),
    manager=poc_data.get("manager", "")
)

print("✓ Prompts loaded and formatted")

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(model.device)

generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=1024
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]

# Save BRD to brd_gen/brd folder with same name as POC file
poc_id = poc_data.get("id", "poc2")
poc_filename = poc_file.stem  # Get filename without extension (poc2)

output_dir = Path(__file__).parent / "brd"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / f"{poc_filename}_BRD.md"
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(response)

print(f"\n✓ BRD saved to: {output_file}")
print("\n" + "="*80)
print("GENERATED BRD:")
print("="*80)
print(response)