# Deep Blue: a glass theme for the cleanyourtv launcher

A restyle of the [cleanyourtv](https://github.com/Gathin23/cleanyourtv) launcher (`com.gathin.tvhome`), made on a
Sony BRAVIA (Google TV). Big photo wallpapers, glass pills and tiles, white logos in the dock, and a quiet blurred
background as soon as you browse the app grid.

| Home | Inputs | App grid |
|---|---|---|
| ![Home](screenshots/1-home.png) | ![Inputs menu](screenshots/2-inputs.png) | ![App grid](screenshots/3-grid.png) |

![Moving between tiles](screenshots/demo.gif)

The point is to use **your own photos**: the theme ships with six public-domain pictures to get you started.

## What it changes

- **White logos on glass, everywhere.** Every tile, in the dock and in the grid, is frosted glass with the app's
  logo in white, at the very place its banner draws it. Twenty-four logos are bundled: YouTube, Netflix, Canal+,
  Prime Video, Disney+, HBO Max, Play Store, Twitch, TED, NordVPN, MLB, Hami Video, LINE TV, Analiti, BrowseHere,
  Capacity Stats, Sony's Media Player, Timers, Notifications and Eco Dashboard, and cleanyourtv's Photos, Game Day,
  Weather and World Clock add-ons. Any other app gets its banner's own logo and text in white, made on the TV.
- **Colour through the focus frame.** The focus frame works like a mask: the app's colour banner shows only inside
  it, and as the frame slides from tile to tile it wipes the colour along with it. The focused tile's name turns
  bold, and stays put.
- **Calm focus.** Every tile sits at 100%, focused or not, with a thin rim and no glow.
- **Rows that scroll under the frame.** In the grid the focus frame keeps one place and the rows scroll under it,
  one row at a time, with the next row peeking at the bottom; rows that would be cut at the top are hidden. On the
  last row the frame moves instead.
- **Blurred grid backdrop.** Press Down from the dock and the photo fades into a heavy blur of itself (shrunk to
  64x36, box-blurred, stretched back), so the app grid reads on soft gradients of the photo's own colours. Back in
  the dock, the photo returns. Computed once per photo when it is decoded: no live blur, cheap on a 1 GB TV.
- **Dock / grid switch.** Rows below the dock stay hidden until you press Down; the scroll and the fades all run on
  one 420 ms ease-out.
- **Top bar pills.** A headphones pill that turns green while your Bluetooth headphones are connected (uses the
  repo's `addons/bluetooth-connect`), a VPN button that turns green while the VPN is up, the inputs menu and
  settings.
- **Clock.** A second time zone under the date (`zone_clocks`), photo captions under the top bar.
- **Font.** [Inter](https://rsms.me/inter/) 4.1 (SIL Open Font License), four static weights subset to Latin.

### v2 (8 December 2026)

White logos on every tile instead of the colour banners, colour shown through the moving focus frame, tiles at
100% with no glow, the grid scrolling under a fixed focus frame, even spacing between the dock and the grid, and
unfocused names at 60% opacity. v1 is tagged `v1`.

v2.1 (9 December 2026) bundles 14 more white logos, 24 in all, and swaps in six new public-domain wallpapers.

## Install

You need a TV already set up with cleanyourtv (debloated, its launcher installed as Home), and the build tools from
cleanyourtv's README (JDK 17, Android SDK 34).

```bash
git clone https://github.com/Gathin23/cleanyourtv
cd cleanyourtv
git checkout b3ba652f            # the launcher version this patch was made on (3.6)
git apply /path/to/this/repo/launcher.patch
```

Then edit `launcher/app/src/main/res/values/config.xml` for your TV (every key added by this patch has a comment
starting with "Local"):

- `zone_clocks`: the second clock, e.g. `Europe/Paris=Paris`, or empty for none.
- `wire_logos` and the dock apps: which bundled white logo goes on which package. `wireframe_all` false keeps
  the white logos to the dock and the colour tiles in the grid.
- `headphones_app` / `headphones_match`: the headphones pill (`AirPods` matches any device whose name contains it).
- `vpn_app`, `vpn_app_logo`: the VPN button. The logo drawn is NordVPN's; set `vpn_app_logo` to false for another VPN.
- `app_keys`: one Sony remote button mapped to the VPN app. Remove it if you don't want that.
- `grid_backdrop`, `glass_style`: the blurred backdrop and the thin focus rim; false / `default` give the stock look back.

Build and install with cleanyourtv's own script, then push the theme:

```bash
launcher/build-and-install.sh
TV_HOST=<tv ip> tools/theme.sh /path/to/this/repo/theme
```

The headphones pill needs one extra permission (the patch adds `BLUETOOTH_CONNECT` to the launcher's manifest), granted
once over ADB:

```bash
TV_HOST=<tv ip> tools/venv/bin/python tools/tv.py 'pm grant com.gathin.tvhome android.permission.BLUETOOTH_CONNECT'
```

Add your photos to `theme/wallpapers/` (1920x1080 JPEGs), with one line per photo in `captions.txt`
(`file.jpg<TAB>Caption`), before pushing.

## Notes

- This is a personal restyle, not part of cleanyourtv itself: the launcher patch is a heavy change, which the
  cleanyourtv rules keep in a separate repository. Tested on one Sony BRAVIA with Google TV.
- The patch was made against one commit; on a newer cleanyourtv it may need small fixes by hand.
- The white logos are the trademarks of their owners, shown only to label the apps. `tools/make_wire.py` shows
  how they were made from the banners and the official logos.
- The APK with this patch is about 820 KB, over cleanyourtv's 576 KB size gate for upstream changes; that gate
  does not matter for a personal build.

## Credits

- Launcher: [cleanyourtv](https://github.com/Gathin23/cleanyourtv) by Gathin, MIT. This patch is MIT as well.
- Font: Inter by Rasmus Andersson, SIL OFL 1.1 (`fonts/Inter-OFL.txt`).
- Logos: drawn from the apps' own banners, with the official vector logos from Wikimedia Commons (Canal+, Prime
  Video, Disney+, HBO Max, Play Store, Twitch, TED, NordVPN) and from the Hami Video and LINE TV websites.
- Wallpapers: see `theme/CREDITS.md` (public domain and CC0, from Wikimedia Commons and rawpixel). The screenshots show
  `036.jpg` (humpback whales) and `019.jpg` (manta rays), the demo `129.jpg` (whale shark).
