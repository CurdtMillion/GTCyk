# Story development handoff

[Story bible](STORY_BIBLE.md) · [Missions](MISSIONS.md) · [Map](WORLD_LORE.md)

**Reference build** — v4.5.13, commit 8195c00. This draft changes documentation only. Proposed mission IDs below are design labels.

## Next playable build

Build one complete slice of *Follow That Van*. The first success criterion is a player with a completed Chapter 1 opening who can speak to BW, wait until dawn, board or follow one van, witness both stops and return with the seal.

1. Read the existing save and translate completion of The Missing Tag into eligibility for 1.02. Keep old incomplete saves playable. Retain the original chapter and exploration data.
2. Separate mission progress from temporary actor state. Persist mission ID, objective, checkpoint, observed stops and rewards. Recreate the mission van once when loading.
3. Use the traffic system for movement. Give the van a predictable route and stop schedule. Confirm both stops fit inside Home Turf before recording directions.
4. Keep the opening montage, OpenAL settings and startup menu intact. Use the existing speech channel. Advancing stops one line. Skipping applies the same progress as watching the scene.
5. Use ordinary patrols and reporting. Test the on-foot route as carefully as boarding. Reserve the Water Works unlock for 1.05.
6. Build the underground map after the surface chapter works. Prototype A, B and C with placeholder geometry before creating later rooms.

## Acceptance checks

- [ ] New Game plays the home opening. Load Game uses the existing orbit.
- [ ] A completed 1.01 save offers 1.02 without replay or a chapter jump.
- [ ] Waiting through midnight schedules exactly one dawn van.
- [ ] Walking and riding can both reveal the second stop.
- [ ] Falling, capture, losing the van and quitting at each checkpoint remain recoverable.
- [ ] Keyboard and controller can advance or skip. No orphaned voices or duplicate rewards.
- [ ] A second visit to a finished mission does not duplicate objectives.
- [ ] Free Roam stays usable. Story mode respects the current chapter.
- [ ] Test on the desktop and the Intel UHD laptop before merging.

## Editing convention

Update the mission sheet first, then the chapter summary if the outcome changed. Record who knows a secret before drafting a scene. Mark new dialogue as recorded only after listening to the in-game cut. Keep the playable milestone tag unchanged.
