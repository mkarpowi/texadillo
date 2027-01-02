<h1><picture><source media="(prefers-color-scheme: dark)" srcset="logo/texadillo-dark.svg"><img src="logo/texadillo.svg" alt="Texadillo" width="420"></picture></h1>

**[See it on its website](https://mkarpowi.github.io/texadillo/)**

A quiet LaTeX editor for the terminal, made for writing on an Android phone or tablet in Termux, and packaged for Ubuntu. It is one Python file, using only the standard library, and it works offline and without X11.

- **It reads as what LaTeX makes of it.** The preamble is a summary of the document, its packages and commands; formulas, tables, lists, captions and references read as text; a figure shows its file and caption. Move into a piece and it turns into its code; move out and it reads again. ^T switches the whole file to code and back. Comments, and any notes you name in the settings, are hidden and saved back exactly as they were.
- **It makes the PDF for you.** ^S saves and runs `latexmk` in the background; ^E goes to the next error, ^P opens the PDF. On the page, **Make PDF** in Settings (or Ctrl+P) says when it is ready or what is wrong, and shows it in the browser.
- **You read and write on the page.** ^R, or `texadillo write`, opens the document in the browser: the text in the PDF's own fonts, with equations, tables and figures typeset by LaTeX with your document's own preamble. Tap a paragraph and write in it, in the same type; tap an equation or a figure and its code opens under the picture. The bar at the top has the file's name, Find, Settings, Talk and a pen, which begins writing where you are reading and ends it again; the bar goes away while you read on and comes back when you scroll back. The terminal follows, and either one can save and undo. A row of tools at the foot has bold, emphasis, headings, lists, formulas, tables, figures and TikZ diagrams; a formula or a diagram is drawn while you write it, and a mistake is named with its line. **LaTeX code** in Settings shows the whole file as it is, also what the page hides. **Settings** sets the size and the width of the text, with three places to start from:

  | | in the hand | a tablet on its side, as a laptop | for |
  |---|---|---|---|
  | Relaxed | 24 px, 50 characters in a line | 30 px, 70 characters | long reading, tired eyes |
  | Balanced | 21 px, 55 characters | 26 px, 80 characters | writing every day |
  | Page | 17 px, 70 characters | 21 px, 80 characters | judging the text as printed, seeing more at once |

  [Rello, Pielot and Marcos (2016)](https://pielot.org/pubs/Rello2016-Fontsize.pdf) found that readers of Wikipedia articles rated 18-point Arial (24 px) easiest to read. In one study reviewed by [Dyson (2004)](https://gwern.net/doc/design/typography/2004-dyson.pdf), readers understood more with 55 characters per line than with 100. [WCAG 2.2, criterion 1.4.8 (Level AAA)](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation) calls for a way to limit lines to 80 characters, or 40 for Chinese, Japanese and Korean.

  Each kind of screen keeps its own choice, so a folded phone and its open screen can differ. Drag the handle at either edge of the text, or use the sliders, up to the whole screen. In the terminal, Alt+← and Alt+→ make the text narrower or wider. Below 45 characters the right edge is left uneven, because stretching short lines opens holes between the words.
- **Your files are at hand.** The panel on the left comes by its button, with a swipe to the right, or with Ctrl+\\; on a wide screen the pin keeps it beside the text. It has the chapters of your document and every other document in the library, by name or the newest first; the outline of the whole document; and what you had open before. Search finds a file by its title or name, and words in the text of all files; a tap leads to the words. Make a new chapter or paper there; rename or delete a file with a long press or its three dots, and the document's `\input` and `\include` lines follow. A deleted file can be brought back from the message that says so, and is kept in `~/.local/state/texadillo/removed`. The chapters before and after are one tap away at the end of the text, and Ctrl+F finds words in it.
- **It keeps versions with git.** The **Git** tab in the side panel, or ^D in the terminal, has the files that changed, a line for what you did, and **Commit**; **Pull** and **Push** for your server, such as GitHub; and the commits before. Tap a file or a commit to see what changed, word by word. The line at the foot takes any other git command. A chapter you made goes in by itself; other new files wait until you tick them. If you and the server changed the same place, nothing is changed until you say whose words to keep there. Texadillo never forces a push by itself, and it asks before you run a command that is known to throw work away. A folder without git gets one with a tap. Git sees your files as they are, so hidden notes and comments go along too.
- **In the colours you like.** As the PDF, white, paper, night, or night when your device is dark; in the PDF's letters or plain ones.
- **You can talk a passage through.** Mark any part of the text, from a few words to several sections with their lists, formulas and figures, press Talk, and say what you want, by typing or dictating. To mark a list, a formula, a table or a figure by itself, press and hold it. With nothing marked, it is about the whole chapter and can change all of it at once, with each change shown in its place. If you began with a passage, press **Whole chapter** to go on about all of it in the same conversation. While you talk, mark any words, also new ones, and what you say next is about those. Claude or Codex answers through its own command-line program, and you see the text change, with every change marked, while you talk. The arrow sends your question and, while an answer is on its way, stops it. Nothing enters your document until you press **Keep it**; **Go back** leaves your text as it was, and one Undo takes back what you kept. If you want none of this, Settings turns Talk off.

  Or have the conversation aloud: tap **Voice** and speak. The text changes, the answer is read to you, and it listens again. Say "keep it", "go back", "read it to me" or "stop", in English or Polish; tap the button while it speaks to take your turn, and the button beside it to change the language it listens for, if your browser is set to more than one. **Settings** on the page has the voice that reads to you, from those your browser offers; each is heard when you choose it, and **Speed** makes it read slower or faster.

  Browsers' voices can sound like machines. For a natural one, paste an API key of [ElevenLabs](https://elevenlabs.io/app/developers/api-keys) in **Settings** and choose among its voices; the same one reads in every language. The key needs access to Text to Speech and permission to read Voices. If ElevenLabs cannot be reached or your credits run out, Texadillo says so and the browser's voice reads on.

  The microphone button, or Ctrl+M, turns the microphone off and on. Off means off at once: nothing more is heard, what was heard so far is not sent, and it stays off, also the next time you talk, until you turn it on. The conversation goes on meanwhile: type, and the answer is still read to you.
- **It remembers what you said.** Each document has one conversation, which goes on when you mark another passage or come back another day. Start a new one in Settings when you like.
- **Settings are a tap away.** ^L in the terminal, or **Settings** on the page: the model to talk with, from the list that Claude Code and Codex give for your account; quick or careful answers, or no Talk at all; colours, library folder, hidden notes. The page also has the language you speak and the voice that reads to you. There is no file to edit.
- **It keeps your work.** Unsaved text is copied every few seconds, because Android may stop Termux at any moment. If another program changes the file, the page follows, or asks which of the two to keep.

```
texadillo              go on where you stopped
texadillo FILE.tex     open a file (or a folder)
texadillo write [FILE] open it, and the page to write on, at once
texadillo pdf [FILE]   make the PDF, and say plainly what went wrong if it fails
texadillo new "Title"  start a paper (without a terminal, print its path and exit)
texadillo settings     choose the model to talk with, colours, folders
texadillo --help       every command and key
```

## Install

On Ubuntu 22.04 or later, download the package from [Releases](https://github.com/mkarpowi/texadillo/releases/latest). You can [verify the package signature](https://github.com/mkarpowi/texadillo/tree/main/signatures) before installing it. In the download folder, run

```
sudo apt install ./texadillo_*_all.deb
```

Or build it yourself:

```
sudo apt install git build-essential debhelper
git clone https://github.com/mkarpowi/texadillo && cd texadillo
dpkg-buildpackage -us -uc -b
sudo apt install ../texadillo_*_all.deb
```

This brings LaTeX and everything else that Texadillo needs, several hundred megabytes if you have no LaTeX yet. `sudo apt remove texadillo` takes the program away and leaves your documents, settings and unsaved copies.

Anywhere else, copy `texadillo` to a folder on your `PATH`, such as `~/.local/bin`, and make it executable.

It needs Python 3.9 or later and a TeX distribution with `latexmk`. The page also needs poppler-utils (`pdffonts`, `pdftocairo`, `pdftoppm`, `pdftotext`), and uses the document's fonts if they are OpenType files that `kpsewhich` can find. The PDF and the browser are opened by `termux-open` and `termux-open-url` on Android and by `xdg-open` on a Linux desktop; without them, for example over ssh, Texadillo shows the file or the address instead.

Settings (^L) are kept in `~/.config/texadillo/config`. Until version 0.11 the program was called texink; your settings, conversations and deleted files come along when you first start it under the new name. The page's pictures are kept in `~/.local/state/texadillo/page`, which can be deleted at any time. The page is served on 127.0.0.1 only, at an address that changes each time, and on Linux only to the user who runs Texadillo.

Git needs `git` installed. It works with your own git settings, name and keys, and reaches your server only when you pull, push, or type a command that does. If it needs a password or a passphrase, pull or push once with ^D in the terminal, where git can ask you.

Talk needs `claude` (Claude Code) or `codex` installed and signed in. Choose the program and model in Settings. When you ask for something, Anthropic or OpenAI receives your request, the document title, your selection and some nearby text. With nothing selected, or when you press **Whole chapter**, Talk sends the body of the open file and may include the chapter name. From 0.14.1, Talk leaves out the preamble, hidden notes and full comment lines. Inline comments can still be sent. If Talk cannot locate a selection, it stops so you can select the passage again. **Update before using Talk in 0.14.0.** That version can send hidden text or the entire file even when you select a passage.

The agents start without tools. Claude Code and Codex keep conversations in their own folders on this device. Texadillo remembers which conversation belongs to each document. Voice uses the browser's speech recognition and voices, which may send audio and the words read aloud to the browser's provider. If you add a key of ElevenLabs and choose one of its voices, the words read aloud are sent to ElevenLabs instead, which may charge your account and keep them in its history. They are sent a few sentences at a time, so what you interrupt is not sent to the end. The key is kept in `~/.config/texadillo/elevenlabs.key`, which only you can read, and is sent to nobody else; **Remove the key** in Settings deletes it. The microphone switches off when you turn it off, while Texadillo speaks, after three silences and when you leave the page. Your keyboard's dictation works too.

## Phones, foldables and tablets

The page and the terminal fit themselves to the screen: a phone upright or on its side, a foldable closed or open, a tablet, or half of any of them in split view. Fold, unfold or turn the device while you write: the piece stays open and the line you are reading stays where it was. If the browser asks for desktop sites, the page corrects its size.

To set up a new Android device, install [Termux](https://github.com/termux/termux-app), then in it:

```
pkg install -y proot-distro &&
proot-distro install ubuntu &&
proot-distro login ubuntu
```

and in Ubuntu, where this logs you in as root, as `apt` needs:

```
apt update &&
apt install -y git python3 latexmk poppler-utils lmodern \
  texlive-latex-extra texlive-latex-recommended texlive-science \
  texlive-fonts-recommended &&
git clone https://github.com/mkarpowi/texadillo \
  ~/texadillo &&
ln -s ~/texadillo/texadillo /usr/local/bin/
```

Add whatever fonts and packages your documents use. If you work in Ubuntu as another user, clone Texadillo as that user and make the link with `sudo`; fonts and packages for TeX can also go in that user's own `~/texmf`, without root. On Samsung devices, add Termux to Settings → Battery → Background usage limits → Never auto sleeping apps, so that Texadillo is not stopped while the browser is in front.

If something looks wrong on a screen, `~/.local/state/texadillo/screens.json` and `page-errors.txt` say what the browser reported. They stay on your device.

## Tests

```
python3 tests/files.py       # files, search, and the text in them; no browser needed
python3 tests/storage.py     # save failures, draft recovery and undo
python3 tests/passages.py    # passage privacy and concurrent edits
python3 tests/voice.py       # the voice of ElevenLabs, its key, and what goes wrong
python3 tests/preview.py     # LaTeX preview cache, retries and cancellation
python3 tests/terminal.py    # the program in a terminal
python3 tests/git.py [commit|pull|merge|run|wait|keys]   # git, with a folder in the place of the server
CHROME=/path/to/chrome-headless-shell python3 tests/look.py [panel|git|write|draw|code|keys|looks|bar|sizes|card|talk|whole|voice|passages]
CHROME=/path/to/chrome-headless-shell python3 tests/site.py   # the public website
```

They use a made-up library in a temporary folder, and never your settings, documents, git settings or browser. Stand-ins answer for Claude and for ElevenLabs, so nothing is sent; `write` and `draw` run LaTeX. On a phone, run one part at a time: Android stops apps that have too many programs open. [Chrome for Testing](https://googlechromelabs.github.io/chrome-for-testing/) has a `chrome-headless-shell`.

## Status

Written for one writer's use and tested only on Android, in Termux with an Ubuntu proot, with Python 3.12, on one book and on a fresh article. The Ubuntu package passes Ubuntu's own checker, but has not been tried on a desktop computer yet; nor has macOS. Reports and fixes are welcome.

## Licence

MIT, see [LICENSE](LICENSE).
