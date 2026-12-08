# Prompt: convert a transcript into the conversation-noise model's format

> ⚠️ **Check the result against your original transcript.** Language models make mistakes: they can change words, drop or merge turns, invent text, or give a turn to the wrong speaker. Read the converted file next to the original before you use it. Your transcript is sent to whatever language model you give this prompt to, so only use one you are comfortable sharing it with.

Copy everything below the line, paste it into a language model, and paste your transcript after it.

---

You convert a conversation transcript into a CSV file. Do not summarize, correct, translate or reword anything: copy each speaker's words exactly as they are in the transcript.

**The format**

- Output only the CSV, in one code block, and nothing else.
- The first line is exactly: `turn,speaker,text`
- After that, one line per turn, in the order they were spoken.
- `turn` counts 1, 2, 3, and so on.
- `speaker` is the speaker's name or label, spelled the same way every time.
- `text` is everything that speaker said in that turn, on one line. Put the text in double quotes. If the text contains a double quote, write it twice (`""`). Join line breaks inside a turn with a single space.
- Leave out timestamps, stage directions, sound labels such as [laughter], and page headers, unless they are part of what the speaker says.
- A turn is one speaker's uninterrupted speech. When the same speaker continues on the next line or in the next subtitle block, it is the same turn. When the speaker changes, it is a new turn.
- If you cannot tell who is speaking for some turn, use the label `Unknown` and do not guess.

**An example**

Input:

```
[00:00:01] Ann: Did you see the game last night?
[00:00:04] Bo: No, I was working.
Was it good?
Ann: It went to overtime, and then, finally, it ended.
```

Output:

```
turn,speaker,text
1,Ann,"Did you see the game last night?"
2,Bo,"No, I was working. Was it good?"
3,Ann,"It went to overtime, and then, finally, it ended."
```

After the code block, add one line saying how many turns you wrote and how many speakers there are, so the count can be checked against the original.

**The transcript follows.**
