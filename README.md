# Local AI Tutor

A free, offline study partner for AI and data science. It runs on your own computer with [Ollama](https://ollama.com), so there are no usage limits, no accounts, and no cost. Written in pure Python with no third-party packages.

## Why I built it

I'm a computer science student building skills in AI and data science. Cloud AI tools have daily usage limits, so I built a tutor that runs locally and works any time, including offline. <!-- Rewrite this in your own words. -->

## Features

- **Eight study modes:** explain, eli5, quiz, practice, socratic, teachback, interview, review (code review)
- **Topic tracking:** set what you are studying with `/topic`
- **Streaming answers:** replies appear as they are generated
- **Automatic notes:** your chat is saved to a dated Markdown file when you quit
- **Model picker:** choose from the models you have installed
- **No dependencies:** uses only the Python standard library

## Requirements

- Python 3.8 or newer
- [Ollama](https://ollama.com) installed and running
- At least one model downloaded (see below)

## Setup

1. Install Ollama and open it.
2. Browse the [Ollama library](https://ollama.com/library), choose a small model that fits your computer's memory, and download it:

   ```bash
   ollama pull <model-name>
   ```

3. Clone this repo and run the tutor:

   ```bash
   git clone https://github.com/asif49720-cloud/Local-Tutor.git
cd Local-Tutor
python local_tutor.py
   ```

   Or name the model directly:

   ```bash
   python local_tutor.py <model-name>
   ```

You can also set the `OLLAMA_MODEL` or `OLLAMA_HOST` environment variables.

## Usage

```
/mode NAME   switch mode (explain, eli5, quiz, practice, socratic, teachback, interview, review)
/topic TEXT  set the topic, for example: /topic SQL joins
/save        save this chat to a notes file
/clear       forget the conversation
/help        show all commands
/quit        save and exit
```

Example session:

```
[explain] you> /topic Python lists
[explain] you> What is the difference between a list and a tuple?
[explain] you> /mode quiz
```

Modes like quiz, interview, and practice start on their own when you switch to them.

## How it works

The script sends your conversation to Ollama's local HTTP API (`/api/chat`) and prints the streamed reply. A system prompt is rebuilt on every message from the current mode and topic. Only the last 12 messages are sent, to keep responses fast on modest hardware. Notes are appended to `tutor_notes_YYYY-MM-DD.md`.

## Limitations

- Small local models are less accurate than large cloud models and can state wrong facts with confidence. Check important answers against your course material.
- Speed and quality depend on your computer and the model you choose.
- It cannot run your code. Use it with Google Colab or Kaggle Notebooks.

## Ideas for improvements

- [ ] Spaced-repetition flashcards generated from the saved notes
- [ ] A daily study plan that follows a course roadmap
- [ ] A simple web interface
- [ ] Tests with a mocked Ollama server
- [ ] Support for loading a course's notes as context

## What I learned

<!-- Fill this in after a week of using and improving it. Hiring managers love this section. For example: how streaming HTTP responses work, how prompts shape tutor behavior, how I handled errors. -->

## License

MIT. Add a `LICENSE` file when you publish the repo.
