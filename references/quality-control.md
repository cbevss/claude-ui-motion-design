# Quality control

Thresholds marked (e) are editorial. Check stills at every cue, then the clip at delivery size.

## Pointer and clicks

- [ ] Every mouse-down is inside its target (read `events` against the layout).
- [ ] Rest before press at least 100 ms (e).
- [ ] Pressed style visible while the button is down; result starts on or after release, within 2 frames at 30 fps (4 at 60).
- [ ] On-screen pointer step below 6% of output width, or motion blur applied (e). `peak_step_px` is before the zoom: run `zoom_keyframes.py --cursor`.
- [ ] Pointer still while text is typed (e).
- [ ] One pointer design; no pointer on touch UI; pointer not parked over text.

## States

- [ ] Each change has a visible cause.
- [ ] Entrances decelerate, exits accelerate and are no longer than entrances.
- [ ] No change shorter than 3 frames unless it is meant as a cut (e).
- [ ] Loading shown for 0.5 to 1 s; progress never reverses (e).
- [ ] Typing finishes before the next click; field focus visible first.

## Camera

- [ ] `max_source_scale` at most 1.00 for bitmap sources.
- [ ] No area outside the canvas visible in any frame.
- [ ] No move during typing or during reading (e).
- [ ] Every important change happens inside the view.
- [ ] `peak_doublings_per_s` under about 3 (e).

## Readability

- [ ] Key text at delivery size at least 3% of frame height, about 32 px at 1080p (e).
- [ ] Still text rests 1 s for up to three words, plus 0.3 s per extra word (e).
- [ ] Nothing readable lies in areas the target platform covers with its own controls.

## Truth and rights

- [ ] Data is fictional and plausible; no real names, addresses or logos.
- [ ] The UI shown matches shipped behaviour; compressed waits do not imply speed the product does not have.
- [ ] Fonts, icons and sounds are licensed for this use; Remotion licence status confirmed for the organisation.

## Technical

- [ ] A frame rendered twice gives identical images; the clip has no flicker when stepped frame by frame.
- [ ] At most three flashes in any second.
- [ ] Exact frame count and frame rate match the edit (`ffprobe -count_frames`).
