# Kitchen hub enclosure

A tabletop enclosure that turns an iPad 6th gen (9.7", landscape) into a copy of the
Google Nest Hub Max: a thin chalk-white screen slab hung on the slanted front of a
fabric-covered base, with a hidden speaker and a voice assistant inside the base.

Status: shape approved as a rough 3D sketch (2026-09-30). No printable model yet.

## Shape

| | Size (mm) |
|---|---|
| Overall | about 264 W × 133 D × 202 H (Hub Max: 250 × 101 × 183) |
| Screen slab | about 264 × 181 × 16, leaning back 15°, bottom edge 28 mm off the table |
| Base | about 196 W × 125 H, narrower than the slab, like the Hub Max |

- **Screen slab.** The iPad (240 × 169.5 × 7.5, Apple's figures) sits in a frame
  frame. A lip overlaps the iPad's black border by about 3 mm and leaves the home
  button reachable. The back comes off so the iPad can be swapped.
- **Base.** Everything lives here, even at the cost of a bigger base. The top is
  plain chalk white with two microphone pinholes, with no button. It's voice-activated
  only. The fabric covers a printed perforated shell, as on the Hub Max.
- **Inside the base.**
  - A voice board lies flat under the top skin: a stripped Voice PE board or a
    custom build, so the design must not depend on the Voice PE's case.
  - A 3" full-range driver fires out through the back fabric.
  - A small amplifier is driven from the voice board's audio output.
  - A sealed USB power brick with at least two outputs: one always on for the voice
    board and amplifier, one feeding the iPad through Richard's Zigbee USB switch
    (thumb-drive size, model to be confirmed).
  - A right-angle Lightning cable from the switch, hidden in a channel inside the
    slab's side frame (the port is on a short side in landscape), crossing into the
    base where the slab meets the fabric front. The port-side frame grows to about
    12–14 mm for the plug; both sides match, so the slab is about 264 mm wide. That
    is wider than the 256 mm bed, and turning it diagonally does not help (any tilt
    makes it take more room, not less), so the frame prints in two pieces joined
    at a seam on the back.
- **Power.** The brick's AC cord is the only cable, leaving the back through a strain
  relief. Brick → Zigbee USB switch → Lightning → iPad, so Home Assistant cycles the
  iPad's charging while the voice board and amplifier stay powered. The brick gets
  vents in the back fabric, away from the driver.
- **Print.** Chalk-white ASA or PETG on the Bambu P2S (256 mm bed), split to fit,
  delivered as a Bambu Studio 3MF.

## Tasks

- [x] Shape sketch approved (2026-09-30)
- [ ] Measure the real iPad: width, height, thickness, home button and Lightning port positions
- [ ] Decide the voice board (stripped Voice PE or custom) and get its real size and microphone positions
- [ ] Bench-test the Zigbee USB switch inline: it really cuts the iPad's power, and the iPad still charges through it
- [ ] Choose the speaker parts (driver, amplifier) and the USB brick, and confirm they fit the base
- [ ] Get the Zigbee USB switch's model and size, and the right-angle Lightning plug's size
- [ ] Generator `create_enclosure.py`, tests first: slab frame and back, base shell with fabric panel, internal cable and power channels
- [ ] Split the parts to fit the P2S bed
- [ ] Fit-test print: a frame corner plus an iPad edge strip
- [ ] Final parts as a Bambu Studio 3MF
