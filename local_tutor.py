#!/usr/bin/env python3
"""Free local tutor for AI and data science.

Needs Ollama running on your computer (https://ollama.com). Uses only the
Python standard library, so there is nothing to pip install.

Run:  python local_tutor.py            (pick a model from the ones you have)
      python local_tutor.py llama3.2   (or name the model yourself)
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date

HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

MODES = {
    "explain": "Explain the idea simply first, then go deeper with a tiny example. End with one question to check I understood.",
    "eli5": "Teach me as if I were five: everyday analogies, no jargon, tiny steps. Then ask one simple question.",
    "quiz": "Quiz me one question at a time. Wait for my answer, give feedback, then ask the next one, a little harder if I do well.",
    "practice": "Give me one hands-on Python or math problem. Do not show the solution until I try or ask for a hint.",
    "socratic": "Guide me with questions only. Never give the answer directly; give small hints.",
    "teachback": "I will explain the topic to you. Grade my explanation out of 10, point out gaps, and ask me to retry the weakest part.",
    "interview": "Act as an interviewer for an entry-level AI or data role. Ask one question at a time, score my answer, then give a short ideal answer.",
    "review": "I will paste code. Review it like a senior engineer: bugs first, then clarity and style. Ask me to fix one thing myself.",
}
KICKOFF = {
    "quiz": "Start the quiz with the first question.",
    "interview": "Start the interview with the first question.",
    "practice": "Give me the first problem.",
}
HELP = """Commands:
  /mode NAME   switch mode: {modes}
  /topic TEXT  set what we are studying (example: /topic SQL joins)
  /save        save this chat to a notes file
  /clear       forget the conversation and start fresh
  /help        show this list
  /quit        save and exit
Anything else you type goes to the tutor."""


def call(path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        HOST + path, data=data, headers={"Content-Type": "application/json"}
    )
    return urllib.request.urlopen(req, timeout=300)


def installed_models():
    with call("/api/tags") as r:
        return [m["name"] for m in json.load(r).get("models", [])]


def pick_model():
    if len(sys.argv) > 1:
        return sys.argv[1]
    if os.environ.get("OLLAMA_MODEL"):
        return os.environ["OLLAMA_MODEL"]
    names = installed_models()
    if not names:
        sys.exit(
            "No models installed yet. Browse https://ollama.com/library, pick a small\n"
            "model that fits your memory, then run:  ollama pull <model-name>"
        )
    if len(names) == 1:
        return names[0]
    for i, n in enumerate(names, 1):
        print(f"  {i}. {n}")
    while True:
        choice = input("Pick a model number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(names):
            return names[int(choice) - 1]


def system_prompt(mode, topic):
    return (
        "You are a friendly, rigorous tutor for a computer science student who wants to "
        "become strong in AI and data science. "
        f"Current topic: {topic or 'not set yet, ask what they want to study'}. "
        f"Current mode: {mode}. {MODES[mode]} "
        "Keep answers short (under about 200 words unless code is needed). Use Python for "
        "code. Be encouraging but honest about mistakes. If you are not sure about a fact, "
        "say so instead of guessing."
    )


def stream_reply(model, messages):
    """Send the chat to Ollama and print the answer as it arrives."""
    payload = {"model": model, "messages": messages, "stream": True}
    text = ""
    with call("/api/chat", payload) as r:
        for line in r:
            if not line.strip():
                continue
            chunk = json.loads(line)
            piece = chunk.get("message", {}).get("content", "")
            print(piece, end="", flush=True)
            text += piece
    print()
    return text


def save_notes(history, topic):
    if not history:
        print("Nothing to save yet.")
        return
    name = f"tutor_notes_{date.today()}.md"
    with open(name, "a", encoding="utf-8") as f:
        f.write(f"\n# Study session {date.today()} - {topic or 'general'}\n\n")
        for m in history:
            who = "Me" if m["role"] == "user" else "Tutor"
            f.write(f"**{who}:** {m['content']}\n\n")
    print(f"Saved to {name}")


def main():
    try:
        model = pick_model()
    except urllib.error.URLError:
        sys.exit("Cannot reach Ollama. Open the Ollama app (or run `ollama serve`) and try again.")

    mode, topic, history, saved = "explain", "", [], 0
    print(f"\nLocal tutor ready (model: {model}). Type /help for commands.")
    print("Tip: start with  /topic Python lists  then just ask questions.\n")

    pending = None
    while True:
        try:
            text = pending or input(f"[{mode}] you> ").strip()
        except (EOFError, KeyboardInterrupt):
            text = "/quit"
        pending = None
        if not text:
            continue

        if text.startswith("/"):
            cmd, _, arg = text[1:].partition(" ")
            arg = arg.strip()
            if cmd == "quit":
                if len(history) > saved:
                    save_notes(history[saved:], topic)
                print("Good session. See you tomorrow!")
                return
            elif cmd == "help":
                print(HELP.format(modes=", ".join(MODES)))
            elif cmd == "mode":
                if arg in MODES:
                    mode = arg
                    print(f"Mode: {mode}")
                    pending = KICKOFF.get(mode)
                else:
                    print("Modes:", ", ".join(MODES))
            elif cmd == "topic":
                topic = arg
                print(f"Topic: {topic or '(none)'}")
            elif cmd == "save":
                save_notes(history[saved:], topic)
                saved = len(history)
            elif cmd == "clear":
                history.clear()
                saved = 0
                print("Conversation cleared.")
            else:
                print("Unknown command. Type /help.")
            continue

        history.append({"role": "user", "content": text})
        messages = [{"role": "system", "content": system_prompt(mode, topic)}] + history[-12:]
        try:
            print("tutor> ", end="", flush=True)
            reply = stream_reply(model, messages)
            history.append({"role": "assistant", "content": reply})
        except urllib.error.HTTPError as e:
            history.pop()
            print(f"\nOllama error {e.code}. Is the model name right? Try `ollama list`.")
        except urllib.error.URLError:
            history.pop()
            print("\nLost connection to Ollama. Make sure it is still running.")


if __name__ == "__main__":
    main()
