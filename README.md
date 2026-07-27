# PiSiftingThroVocab
A high speed vocabulary sifter built for macOS. Paste an entire book, and it instantly filters out common filler words. It then analyzes the remaining unique terms and exports them as a CSV file with MacOS definitions, ready to be imported into Anki for targeted flashcard studying.

## Features
- **Mac Native Offline Dictionary**: On the fly memory compiled Swift bridge helper used to query macOS dictionary allowing for word retrival offline.
- **Speed Efficent**: Stripped down code allows for fast word retival and quering to provide a CSV output.
- **Bloat Free**: Compiles code completely via pipeline memory streams without writing temporary junk files to your disk.
- **Anki Integration** Outputs a CSV file in the same directory as the script, this CSV can be later imported into Anki for vocab review.

## Howto Run
1. Clone this repository or download the `.py` script.
2. Open your Terminal, navigate to the folder, and run:
   ```bash
   python3 PiSiftingThroVocab.py
   ```
## Controls
- `F`: Skip word / Don't add to stufy list
- `J`: Add word to study list
- `Spacebar`: Continue to next card after reviewing a definition
- `Q`: Save current progress and exit safely to main menu
- `Z`: Come back to a word
