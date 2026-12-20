import ollama

MODEL = "llama3.2"
QUESTION = "In one sentence, what does 'passive-interface default' do in OSPF on Cisco IOS?"


def ask(question, temperature):
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": question}],
        options={"temperature": temperature},
    )
    return response["message"]["content"].strip()


for temp in (0.0, 1.2):
    print(f"\n=== temperature {temp} ===")
    for run in range(1, 4):
        print(f"Run {run}: {ask(QUESTION, temp)}")
