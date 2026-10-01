# Kitchen hub enclosure

A tabletop enclosure that turns an iPad 6th gen (9.7", landscape) into a copy of the
Google Nest Hub Max: a thin chalk-white screen slab hung on the slanted front of a
fabric-covered base, with a hidden speaker and a voice assistant inside the base.

Status: shape approved as a rough 3D sketch (2026-09-30). No printable model yet.

## Shape

| | Size (mm) |
|---|---|
| Overall | about 251 W × 133 D × 202 H (Hub Max: 250 × 101 × 183) |
| Screen slab | 251 × 181 × 16, leaning back 15°, bottom edge 28 mm off the table |
| Base | about 196 W × 125 H, narrower than the slab, like the Hub Max |

- **Screen slab.** The iPad (240 × 169.5 × 7.5, Apple's figures) sits in a 5.5 mm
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
  - A 5 V supply and a switch for the iPad's charging complete the contents.
- **Power.** One cable leaves the back. The voice board and amplifier stay powered.
  The iPad's charging is switched inside the base and controlled from Home Assistant.
- **Print.** Chalk-white ASA or PETG on the Bambu P2S (256 mm bed), split to fit,
  delivered as a Bambu Studio 3MF.

## Tasks

- [x] Shape sketch approved (2026-09-30)
- [ ] Measure the real iPad: width, height, thickness, home button and Lightning port positions
- [ ] Decide the voice board (stripped Voice PE or custom) and get its real size and microphone positions
- [ ] Choose the speaker parts (driver, amplifier, 5 V supply, iPad charge switch) and confirm they fit the base
- [ ] Generator `create_enclosure.py`, tests first: slab frame and back, base shell with fabric panel, internal cable and power channels
- [ ] Split the parts to fit the P2S bed
- [ ] Fit-test print: a frame corner plus an iPad edge strip
- [ ] Final parts as a Bambu Studio 3MF
