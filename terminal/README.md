# DAISY09 Cyberpunk Terminal

A rotating capybara appears in a curtain of neon-blue Chinese characters. The demo runs for seven seconds by default and adjusts to the size of your terminal.

## Run from the repository root

Use Python 3.6 or later and a Unicode terminal with a font that displays Chinese characters. No extra packages are required.

```sh
python3 terminal/fullscreen.py
```

For continuous playback, run this command and press **Ctrl+C** to stop.

```sh
python3 terminal/fullscreen.py --loop
```

The animation uses the alternate screen on compatible terminals, so your previous shell output returns when it ends. It skips drawing in panes smaller than 12 columns by 6 rows. Enlarge the pane if the screen looks blank. Redirected output stays empty.

## Run the tests

```sh
python3 -m unittest discover -s terminal -p 'test_*.py'
```
