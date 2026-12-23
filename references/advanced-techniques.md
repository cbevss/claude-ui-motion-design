# Advanced techniques

## Direct the eye, one subject at a time

A UI frame has dozens of equal-looking elements. Rank what the viewer should see and remove competition in this order: frame tighter; delay unrelated motion (counters, avatars, badges); dim the surroundings to 40 to 60% with a rectangle cut-out; only then add a callout (`motion-graphics`). Simplify the data itself: four rows read, twenty do not.

## Stage a state change in three parts

1. **Cause:** pointer arrives and rests, pressed style shows.
2. **Response:** the container changes first (panel, row space opens).
3. **Content:** text and values arrive 2 to 4 frames later, staggered 1 to 3 frames between siblings, total stagger under 200 ms.

Then hold, and mark the result once (a tint that fades over about 400 ms). `examples/advanced/` does this with the new row.

## Keep identity across states

When a card becomes a page, interpolate the card's rectangle to the page's rectangle and cross-fade contents in the middle third. Cutting from one to the other loses the connection that makes software feel coherent. Interpolate `left, top, width, height` separately; do not scale text non-uniformly.

## Rehearse the camera like an operator

- Begin the zoom a few frames after the cause, never before the viewer has seen where the pointer is going.
- Arrive before the typing starts. Typing during a zoom is unreadable.
- A shot usually needs one push in and one pull out. A third move needs a reason.
- Cut instead of travelling when two details are more than about two view widths apart and the relationship between them does not matter.

## Motion blur

At 30 fps a fast panel or pointer steps visibly. Remedies in order: longer duration, 60 fps delivery, then motion blur (Remotion has `@remotion/motion-blur`; not exercised here). Blur the moving object, not static text, and check the render cost: every sample is another paint.

## Cursor size and style

A pointer at true size disappears on a phone. Draw it 1.3 to 2 times system size, keep one pointer design through the film, and let it grow by about the square root of the zoom (`zoomFollow={0.5}`), so it reads as part of the screen without filling it. Fade it out when it has nothing to do; a parked pointer pulls the eye.

## Touch instead of pointer

For phone UI, plan with `"pointer": "touch"` and draw it with `Touch.tsx`, which shows a translucent disc about 44 design pixels across (scaled with the device) that appears on contact and leaves with a fading ring. Do not show a mouse arrow on a phone. A swipe accelerates and releases while still moving, so the content decelerates after the finger lifts; a minimum-jerk scroll that stops with the finger reads as a mouse wheel. The `flick` action does this: with the finger down for 25% of the time it covers a third of the distance and lets go at 2.67 times the average speed (editorial model).

## Sound

Time clicks and keys from the same `events` and `keys` arrays, so audio and picture cannot drift. Under music, use fewer and quieter UI sounds. Sound design itself is outside this skill.

## Accessibility and safety of the film

No more than three flashes per second. Large fast zooms and parallax can trigger vestibular discomfort; WCAG 2.3.3 addresses interaction animation on the web, and the same restraint serves video. Do not carry meaning by colour or motion alone: the toast says "Task created".
