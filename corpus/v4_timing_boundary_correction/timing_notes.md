# Timing / boundary correction notes (AVL-23)

**Date recorded:** 2024-10-24  
**Owner:** Emmanuel Campeau  

## Method

Aligned split boundaries to **AVL-15 primary word timestamps** on the proxy picture/audio:

| Block | v3 provisional | v4 locked |
|-------|----------------|-----------|
| BLK_0005 end | 46.80 | **46.92** (`compte.`) |
| BLK_0006 | 46.80–50.80 | **47.94–50.46** (`Il vérifie` → `ordinateur.`) |
| BLK_0007 | 50.80–56.60 | **51.02–56.32** (`Non,` → `euros.`) |
| BLK_0008 start | 56.60 | **57.06** (`Un`) |

## TTS windows

See `timing_windows.json`: each block has `tts_window_ms` = FR picture duration.  
Downstream EN TTS must fit with adaptive rate (U3); `overflow_flag` starts false until measured.

## Drift vs v3

Mean abs start drift: 227.5 ms;  
mean abs end drift: 92.5 ms.  
Details: `drift_vs_v3/`.

## Remaining (honest)

Narrative blocks BLK_0001–0003 still end mid-phrase (ASR segmentation). Full sentence re-blocking can wait for Leo master / denser corpus; proxy S4 gate can proceed with these windows.
