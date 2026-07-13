<div align="center">

# Ask My Substack Articles!

<img src="https://github.com/user-attachments/assets/69882420-9a88-4051-bf4b-1d1a3e672eac" width="700" alt="Ask My Articles Screenshot">

</div>

<div align="center">

## Why I made this

I've been writing for years, but most of it ended up buried in an archive after one read. I wanted to build something that let people actually explore those ideas.

Around the same time, my brother mentioned semantic caching. I went down the rabbit hole, had a lot of fun learning how it worked, and decided to build it myself. This project became both: a way to make years of writing conversational, and an excuse to learn something new.


## What it does

</div>

- Ask questions about your published writing and ideas in plain English
- Answers are based on your own essays and articles instead of making things up
- Uses semantic caching, so similar questions reuse previous answers even if they're worded differently
- Only calls the LLM when there's nothing relevant in the cache
- Includes a small insights terminal that shows whether the response came from the cache, your data, or a live model call, plus how many live calls have been made this session
- Saves previous questions in a history sidebar so you can revisit them anytime

## The idea

I didn't want this to feel like searching a database.

I wanted it to feel more like talking to someone who's spent hours reading your work and actually remembers it. That's why the interface leans into a premium editorial design, the little terminal, and the glowing highlights whenever a live model call happens. They're small details, but they make it feel more conversational than transactional.

## Stack

- Flask
- CSV exports from Substack as the knowledge base
- Semantic caching for repeated questions
- Gemini API for generation when a cached answer isn't available
