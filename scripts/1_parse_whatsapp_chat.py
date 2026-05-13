import re
import os
import json

def extract_press_notes(chat_path):
    with open(chat_path, encoding='utf-8') as f:
        lines = f.readlines()

    press_notes = []
    current_note = []
    is_note = False

    for line in lines:
        if re.match(r"(\d{1,2}/\d{1,2}/\d{2,4}),", line):
            if current_note:
                note_text = "\n".join(current_note).strip()
                if len(note_text.split()) > 10:
                    press_notes.append(note_text)
                current_note = []
            is_note = "పత్రికా ప్రకటన" in line or "PRESS RELEASE" in line or "📰" in line
        if is_note or (current_note and not re.match(r"(\d{1,2}/\d{1,2}/\d{2,4}),", line)):
            current_note.append(line.strip())

    if current_note:
        note_text = "\n".join(current_note).strip()
        if len(note_text.split()) > 10:
            press_notes.append(note_text)

    return press_notes

def convert_to_json(note):
    lines = note.split("\n")
    headline = ""
    body = ""
    quote = []
    contact = ""

    for line in lines:
        if line.startswith("*") and line.endswith("*"):
            if not headline:
                headline = line.strip("* ")
            else:
                quote.append(line.strip("* "))
        elif "జారీ చేసిన వారు" in line or "Issued by" in line:
            contact = line.strip("* ")
        else:
            body += line + " "

    return {
        "headline": headline.strip(),
        "body": body.strip(),
        "quote": quote,
        "boilerplate": "ప్రజలకు సమాచారం అందించడమే మా లక్ష్యం.",
        "contact": contact
    }

if __name__ == "__main__":
    input_file = "WhatsApp.txt"
    output_file = "parsed_notes/press_notes.jsonl"

    notes = extract_press_notes(input_file)
    with open(output_file, "w", encoding="utf-8") as f:
        for note in notes:
            structured = convert_to_json(note)
            f.write(json.dumps(structured, ensure_ascii=False) + "\n")
    print(f"✅ Extracted {len(notes)} press notes.")