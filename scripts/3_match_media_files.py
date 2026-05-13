import os
from shutil import copyfile

def match_media(note_title, media_dir, output_dir):
    base_name = note_title.lower().split()[0]
    for file in os.listdir(media_dir):
        if base_name in file.lower():
            copyfile(os.path.join(media_dir, file), os.path.join(output_dir, file))
            print(f"Copied: {file}")

if __name__ == "__main__":
    match_media(
        note_title="CognitBotz Launches AI CoE in Hyderabad",
        media_dir="../data/Media",
        output_dir="../media_matched"
    )