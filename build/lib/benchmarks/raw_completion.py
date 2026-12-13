"""Time identical warm raw completions through a local HTTP endpoint."""
import argparse
import hashlib
import json
from time import perf_counter
from urllib.request import Request, urlopen


def measure(port, model, repeats):
    prompt = "A local inference engine shares memory between the CPU and GPU. " * 36
    for i in range(repeats + 1):
        data = dict(model=model, prompt=prompt, temperature=0, repetition_penalty=1,
                    max_tokens=128, stream=False)
        request = Request(f"http://127.0.0.1:{port}/v1/completions", data=json.dumps(data).encode(),
                          headers={"Content-Type": "application/json"})
        start = perf_counter()
        with urlopen(request, timeout=300) as response:
            body = json.load(response)
        elapsed = perf_counter() - start
        text = body["choices"][0]["text"]
        print(json.dumps(dict(warmup=i == 0, seconds=elapsed, usage=body["usage"],
                              text_sha256=hashlib.sha256(text.encode()).hexdigest(),
                              text=text if i == 0 else None)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=int)
    parser.add_argument("model")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    measure(args.port, args.model, args.repeats)
