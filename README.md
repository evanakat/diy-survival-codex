# Build your own Survival Codex

Last updated December 22, 2026

You can build a close equivalent for about $65 before shipping and tax, using one ready-made board, free firmware and a 3D-printed case. The [Survival Codex](https://survivalcodex.com/products/survival-codex) costs $249 on pre-order and ships in June 2027. No soldering or programming is needed.

## What you are copying

The Survival Codex is a small e-ink reader with a preloaded library. Its page describes a pre-production design, and does not name its processor or software. This build matches the reading functions, but not the sealing or drop protection.

| Feature | Survival Codex (stated) | This build |
| --- | --- | --- |
| Screen | 4.26 in e-ink, 800 × 480, 4 greys | 3.97 in e-ink, 800 × 480, 4 greys |
| Storage | 64 GB | 16 GB card in the kit, or your own card |
| Battery | At least 3,000 mAh | Included. Waveshare does not state the capacity; an image filename suggests 1,500 mAh |
| Controls | 5 buttons | 3-way rocker plus 2 buttons |
| Charging | USB-C | USB-C |
| Wikipedia | 16,000+ articles, text only | Your choice, text only |
| Maps | World map plus one region | Any map you download |
| Your own documents | Planned, not yet built | Yes, from day one |
| Sealed, drop and cold targets | Yes | No. Use a waterproof pouch |

## Parts and prices

Order the Basic Kit version of the board. It is the only version that includes the battery, USB cable, 16 GB card and card reader together. The screen and all the controls (a 3-way rocker, a PWR button and a BOOT button) are already fitted to the board, so you do not buy buttons separately.

| Part | Quantity | Price (USD) | Price basis |
| --- | --- | --- | --- |
| [Waveshare ESP32-S3-ePaper-3.97, Basic Kit](https://www.waveshare.com/esp32-s3-epaper-3.97.htm) | 1 | 47.99 | Top of the listed $34.99 to $47.99 range. The page does not show which version costs what |
| Printed case, from `survival-codex-case.stl` | 1 | 2 | Estimate for about 34 g of PETG on your own or a library printer |
| M2 × 10 mm socket-head screws and M2 nuts | 4 each | 10 | Estimate for a small assortment |
| Electrical tape | 1 roll | 3 | Estimate |
| **Total** |  | **about 63** | Before shipping and tax |

The case files are in the [`case`](case) folder. The case was designed for this board. If you have no printer, allow roughly $15 to $25 more for a print service (estimate). The free [clackups case](https://www.printables.com/model/1843475-enclosure-for-waveshare-esp32-s3-epaper-397) is an alternative, but it needs M2 × 16 mm screws.

### Optional extras

| Extra | Price (USD) | Notes |
| --- | --- | --- |
| [SanDisk 32 GB microSD card](https://www.walmart.com/c/kp/sandisk-32gb-microsd) | 16 to 26 | Walmart prices from October 2026. Larger cards, such as 128 GB, should also work, but none has been tested on a real board |
| 10 W folding solar panel with USB output | 30 to 100 | The low end is an estimate. The [Goal Zero Nomad 10 lists at $99](https://www.treelinereview.com/gearreviews/best-portable-solar-panels) |
| [3,000 mAh battery, 1.25 mm plug](https://ameridroid.com/products/3-7v-3000mah-103665-lipo-battery-w-jst-1-25-connector) | 8.95 | 65 × 36 × 10 mm. It needs a case 6 mm deeper than this one and M2 × 16 mm screws. Check polarity first |
| Waterproof pouch | 10 | Estimate. The printed case is not sealed |

### If you would rather not assemble anything

The [Xteink X4 Classic](https://www.xteink.com/products/xteink-x4) is a finished 4.3 in reader that runs the same family of firmware. It was $59 but sold out on December 21, 2026. The content steps below also apply to it, but use the [main CrossPoint installer](https://crosspointreader.com/#flash-tools) instead of Cross-share. Buy it from xteink.com, because [some units from other stores ship locked](https://github.com/crosspoint-reader/crosspoint-reader#usb-locked-devices-xteink-unlocker).

## What to download

Everything here is free. You need a Mac, Windows or Linux computer with about 10 GB of free space.

### Software you need

| Software | What it does | Download |
| --- | --- | --- |
| Chrome or Edge | Installs the firmware. Safari and Firefox cannot | [Chrome](https://www.google.com/chrome/) or [Edge](https://www.microsoft.com/edge/download) |
| Cross-share | The firmware for this exact board, an unofficial version of [CrossPoint Reader](https://github.com/crosspoint-reader/crosspoint-reader) | Nothing to save. It installs from [cross-share.fizban.net](https://cross-share.fizban.net/) |
| Python 3.11 or newer | Runs the converter | [Mac](https://www.python.org/downloads/macos/) or [Windows](https://www.python.org/downloads/windows/) |
| [`codex.py`](codex.py) and [`titles.txt`](titles.txt) | The converter, and a list of 202 starter articles | Included in this repository |

The reader opens EPUB books, plain text and page images. It cannot open PDFs, map files or Wikipedia archives, so `codex.py` converts them. It uses five free Python packages, which you install with one command in step 4.

### Software you may need

| Software | When you need it | Download |
| --- | --- | --- |
| OrcaSlicer | You print the case on your own 3D printer. A print service does not need it | [orcaslicer.com](https://www.orcaslicer.com/download/) |
| SD Memory Card Formatter | The memory card needs reformatting on Windows. Macs have Disk Utility built in | [sdcard.org](https://www.sdcard.org/downloads/formatter/) |
| calibre | You own books in formats other than EPUB, without copy protection | [calibre-ebook.com](https://calibre-ebook.com/download) |
| Kiwix | You want to browse the Wikipedia download on your computer first | [Mac App Store](https://apps.apple.com/us/app/kiwix/id997079563) or [kiwix.org](https://kiwix.org/en/applications/) |

### Case files

These are in the [`case`](case) folder of this repository.

| File | Use it when |
| --- | --- |
| `survival-codex-case.stl` | You print both parts together. They need a bed of about 115 × 140 mm |
| `case-front.stl` and `case-back.stl` | A print service wants one file per part, or you reprint one part |

### Topographic maps

Start with the USGS Map Locator if you live in the United States. Step 7 explains how to use it.

| Source | Best for | Choose this format |
| --- | --- | --- |
| [USGS Map Locator](https://store.usgs.gov/map-locator) | Current US maps at 1:24,000, the usual hiking scale | GeoPDF |
| [USGS topoView](https://ngmdb.usgs.gov/topoview/viewer/) | Older US maps, 1884 to 2006, as well as current ones | GeoPDF |
| [USGS topoBuilder](https://topobuilder.nationalmap.gov/) | A US map centered on your own location, so it is not split across sheets. The link arrives by email | PDF |
| [National Map Downloader](https://apps.nationalmap.gov/downloader/#/maps) | Many US maps at once, by county or state | US Topo, GeoPDF |
| [Forest Service FSTopo](https://data.fs.usda.gov/geodata/rastergateway/states-regions/states.php) | National forests | PDF |
| [National Park Service](https://www.nps.gov/carto/app/) | Visitor maps of parks. Few have contour lines | PDF or JPG |
| [CalTopo](https://caltopo.com/map.html) | A small custom map. Free accounts print up to five letter-size pages | PDF |
| [Natural Resources Canada](https://ftp.maps.canada.ca/pub/nrcan_rncan/raster/topographic/) | Canada at 1:50,000. This [archived set](https://open.canada.ca/data/en/dataset/d248b5be-5887-4cfb-942f-d425d82e6ea9) is no longer updated | PDF or TIFF |
| [University of Texas map library](https://maps.lib.utexas.edu/maps/world.html) | World maps, such as [Physical Map of the World 2015](https://maps.lib.utexas.edu/maps/world_maps/world_physical_2015.pdf) | PDF |

For other countries, look for a PDF, TIFF, PNG or JPG from the national mapping agency.

### Wikipedia, manuals and books

| Content | Download | Size or format |
| --- | --- | --- |
| Wikipedia, most popular articles | `wikipedia_en_top_nopic` from [Kiwix](https://download.kiwix.org/zim/wikipedia/) | 3.2 GB |
| Wikipedia, medicine only | `wikipedia_en_medicine_nopic`, same page | 1.0 GB |
| Army survival manual | [ATP 3-50.21](https://irp.fas.org/doddir/army/atp3-50-21.pdf), September 2018 | PDF |
| Army first aid manual | [ATP 4-02.11](https://www.army.mil/article/291504/medcoe_publishes_atp_4_02_11_casualty_response_tactical_combat_casualty_care_and_first_aid), March 2026. It replaces TC 4-02.1 | PDF |
| Emergency preparedness | [FEMA Are You Ready guide](https://www.ready.gov/sites/default/files/2021-03/are-you-ready-guide.pdf) | PDF |
| Food preservation | [USDA Complete Guide to Home Canning](https://nchfp.uga.edu/resources/entry/about-the-usda-guide-to-home-canning-2015-revision) | Eight PDFs |
| Novels and reference books | [Project Gutenberg](https://www.gutenberg.org/) | EPUB |

Wikipedia sizes are from a [Kiwix mirror listing](https://www.mirrorservice.org/sites/download.kiwix.org/zim/wikipedia/) on December 21, 2026. Files marked `nopic` have full text without pictures. Files marked `mini` hold only each article’s introduction.

## Build instructions

Steps 1 to 3 get the board working. Steps 4 to 8 fill it with your library. Step 9 puts it in its case, once you know that everything works.

### 1. Install the firmware

1. Leave the battery unplugged. Connect the board to your computer with the USB-C cable from the kit.
2. Open [cross-share.fizban.net](https://cross-share.fizban.net/) in Chrome or Edge.
3. Select the Waveshare ESP32-S3-ePaper-3.97 and the newest release without `rc` in its name. When this was written, that was `2.0.0-ws397`.
4. Click **Connect & flash** and choose the board’s serial port. If no port appears, unplug the board, hold its BOOT button and plug it in again.
5. Agree to erase the board, because this is a first install. This removes Waveshare’s demo program.
6. Wait 2 to 3 minutes with the cable connected and the tab open.

**Check:** the reader’s home screen appears.

### 2. Connect the battery

1. Unplug the USB cable.
2. Find the battery socket on the board, marked BAT. The speaker uses a similar small plug, so check the label.
3. Push in the battery that came with the kit. Then plug in USB-C to charge it.

If you use any other battery, compare its red and black wires with the original first. Small plugs of this type are not wired the same way by every maker, and a reversed battery can destroy the board or start a fire. Never use a swollen or punctured battery.

**Check:** unplug USB. The reader still responds to its buttons.

### 3. Prepare the memory card

The card can be formatted as FAT32 or exFAT, because the firmware’s code reads both. New cards normally use one of the two, so try yours before you reformat it. If you bought a larger card, get the 16 GB card from the kit working first.

1. Put the card in the card reader and plug it into your computer.
2. Copy one EPUB book onto it, for example from Project Gutenberg.
3. Eject the card, put it in the board and open the book from **Browse Files**.

**Check:** the book opens. If the card is not detected, reformat it. This erases everything on it, so make sure you select the right card.

- **On a Mac:** open Disk Utility and choose **View → Show All Devices**. Select the card itself, click **Erase**, then pick **MS-DOS (FAT)** and **Master Boot Record**. For a card over 32 GB, pick **ExFAT** instead of MS-DOS (FAT).
- **On Windows:** use the SD Memory Card Formatter.

### 4. Set up the converter

Follow the part for your computer. The commands in steps 5 to 7 are then the same on both.

#### On a Mac

You need macOS 13 or newer. Both Apple silicon and Intel Macs work.

1. Download the newest macOS installer from [python.org](https://www.python.org/downloads/macos/) and run it.
2. In Finder, choose **Go → Home** and make a folder called `codex`.
3. Put `codex.py` and `titles.txt` in it. Make a folder called `maps` inside it too.
4. Open **Terminal** from Applications → Utilities.
5. Paste these lines one at a time and press Return after each:

```
cd ~/codex
python3 -m venv venv
source venv/bin/activate
python -m pip install libzim beautifulsoup4 lxml pymupdf pillow
```

The third line switches on a private copy of Python for this project, and `(venv)` appears at the start of the prompt. Each time you open a new Terminal window, run these two lines before you convert anything:

```
cd ~/codex
source venv/bin/activate
```

#### On Windows

1. Install [Python](https://www.python.org/downloads/windows/) and tick the option that adds Python to PATH.
2. Make a folder called `codex` and put `codex.py` and `titles.txt` in it. Make a folder called `maps` inside it too.
3. Open the `codex` folder, right-click an empty area and choose **Open in Terminal**.
4. Run this command:

```
python -m pip install libzim beautifulsoup4 lxml pymupdf pillow
```

**Check:** run `python codex.py --help`. It should list `wiki`, `manual` and `map`.

### 5. Convert Wikipedia

Wikipedia downloads as one very large file that the reader cannot open. The script takes the articles you want out of it and turns them into ordinary e-books.

1. Open the [Kiwix download page](https://download.kiwix.org/zim/wikipedia/). Kiwix is a nonprofit that packages Wikipedia for offline use.
2. Download the newest file whose name starts with `wikipedia_en_top_nopic`.
3. Move it into your `codex` folder. Do not unzip it.
4. Paste this command into the terminal. Change the date to match your file’s name.

```
python codex.py wiki wikipedia_en_top_nopic_2026-12.zim card --titles titles.txt --name Survival
```

| Part of the command | What it means |
| --- | --- |
| `python codex.py wiki` | Run the script and convert Wikipedia |
| `wikipedia_en_top_nopic_2026-12.zim` | The file you downloaded |
| `card` | The folder for the results. The script creates it |
| `--titles titles.txt` | Convert only the articles on this list |
| `--name Survival` | The name for this set of books |

**Check:** the script prints a line that starts with `Done`, and the `card` folder now has two folders:

- **Wikipedia:** eight e-books, one for each topic, such as First aid, or Food and farming. Each article is a chapter.
- **dictionaries:** short introductions to the same articles, which you can look up while reading.

If it lists articles as “Not in this ZIM”, the download does not have those titles. The rest are still converted.

#### Choose your own articles

Open `titles.txt` in any text editor. A line that starts with `#` begins a new book, and each line under it is one article. Copy titles exactly as Wikipedia shows them, save the file and run the command again.

```
# Knots and ropes
Bowline
Rope
Knot
```

#### Convert everything in a download

Without a list, the script converts every article, 100 to a book. This suits a single-subject download such as `wikipedia_en_medicine_nopic`. Try the first 300 articles:

```
python codex.py wiki wikipedia_en_medicine_nopic_2026-10.zim card --name Medicine --limit 300
```

If you like the result, run it again without `--limit 300`. The full run can take a long time, so keep the computer awake.

### 6. Convert manuals

Download the PDFs you want from the list above into your `codex` folder. Then run one command for each:

```
python codex.py manual atp3-50-21.pdf card --title "Army Survival"
python codex.py manual are-you-ready-guide.pdf card --title "FEMA Are You Ready"
```

Pages become images that keep their diagrams. You read them with the device turned sideways. Add `--flip` if you want to turn it the other way.

**Check:** `card` now has a `Manuals` folder with one file for each PDF.

### 7. Download and convert topographic maps

#### Get a current US map

1. Open the [USGS Map Locator](https://store.usgs.gov/map-locator).
2. Zoom in on your area and double-click the map to place a marker.
3. Click **View Products**.
4. Set **Map Scale** to 1:24,000 and use the **Map Year** slider to show the newest maps.
5. Download the PDF, which is free, and move it into your `codex/maps` folder.

Each sheet covers an area about 8.6 miles from north to south. Get the sheets around yours too, because roads and trails run off the edge.

#### Get an older US map

Older maps can show springs, mines and tracks that newer ones leave out.

1. Open [topoView](https://ngmdb.usgs.gov/topoview/viewer/) and type a place into the location box.
2. Click the map, then choose a map from the list of records.
3. Choose **GeoPDF** as the download format.

#### Get a map centered on one place

1. Open [topoBuilder](https://topobuilder.nationalmap.gov/) and choose **7.5-Minute Topo**.
2. Search for an address, then click **Custom Select** to position the map.
3. Choose PDF, add the map to your cart and check out with your email address. It is free, and USGS says it usually arrives within 24 hours.

#### Get a Canadian map

1. Open the [map folder](https://ftp.maps.canada.ca/pub/nrcan_rncan/raster/topographic/). Its `index` folder has a file that opens in Google Earth and shows sheet numbers.
2. Open the `50k` folder and follow the sheet number. Sheet 92 E/10 is in folder `92`, then `E`.
3. Download the file, unzip it and use the TIFF or PDF inside.

#### Convert the maps

For one map, type the start of the command, then drag the map file onto the terminal window to fill in its name. Finish with `card` and a title:

```
python codex.py map maps/CO_Estes_Park_20220315_TM_geo.pdf card --title "Estes Park"
```

To convert every PDF in the `maps` folder at once on a Mac, paste this line. Each map keeps its file name as its title.

```
for f in maps/*.pdf; do python codex.py map "$f" card; done
```

| Add this | When |
| --- | --- |
| `--dpi 300` | Small text is hard to read. The default is 200 |
| `--dpi 120` | The script says the map is too tall |
| `--page 2` | The PDF has several pages and you want the second |
| `--keep-photos` | You want the aerial photo and shading left in. They are hard to read on e-ink |

**Check:** `card` now has a `Maps` folder. A 1:24,000 sheet takes about 8 MB, so 100 sheets fit in less than 1 GB.

#### Read a map on the device

The first screen is an overview with a lettered grid. Find your square, such as E9, then press the rocker in and choose E9 from the contents to see it in full detail. Neighboring squares overlap slightly. Maps are in black, white and grey, so check any map that relies on color before you depend on it.

### 8. Load the card

1. Copy everything inside the `card` folder to the top level of the memory card. You should see `Wikipedia`, `Manuals`, `Maps` and `dictionaries` there.
2. Add a `Books` folder for your EPUB novels.
3. Eject the card safely and put it back in the board. On a Mac, click the eject symbol beside the card in Finder.
4. On the device, open **Settings → Library → Refresh Library**.
5. Open **Settings → Reader → Dictionary** and choose your Wikipedia dictionary. Only one can be active at a time.

**Check:** open one article, one manual and one map.

### 9. Print and assemble the case

**Measure first.** The case was drawn around an estimated battery size. The kit battery must be no larger than 66 × 42 mm and about 5 mm thick. If it is thicker, these files will not fit and you need a deeper case.

#### Print it

1. Open `survival-codex-case.stl` in OrcaSlicer, or send it to a print service. The units are millimeters.
2. Keep both parts as they are laid out, with their flat outer faces on the bed. They need no supports.
3. Print in PETG with 0.2 mm layers, 4 walls and 25% infill. PLA also works, but it can soften in a hot car or direct summer sun.

#### Put it together

1. Test the fit without the battery. The board should drop into the front shell without force.
2. Unplug USB and take out the memory card.
3. Lay the back cover down with its inside facing up. Put the battery in the shallow pocket and hold it with electrical tape. Do not pinch its wires.
4. Stick the speaker over the small round holes and cover its metal parts with tape. You can also leave the speaker out.
5. Rest the board on the raised frame with its screen facing up, and check that the battery is plugged in.
6. Lower the front shell over the board. The buttons, rocker and USB-C port should line up with their openings.
7. Push the four nuts into the six-sided pockets on the back. Put the four M2 × 10 mm screws in from the front.
8. Tighten until snug, then stop. Overtightening can crack the screen. If the halves do not close easily, open the case and look for a trapped wire.
9. Put the memory card back in.

**Check:** every button still clicks and the USB-C port is clear.

## Using and maintaining it

| Action | Control |
| --- | --- |
| Move or turn pages | Push the rocker up or down |
| Open or confirm | Press the rocker in |
| Go back, or wake from sleep | BOOT button |
| Find a book, manual or map | **Library**, then Search. It searches titles and authors, not the text inside |
| Jump to an article or map square | Press the rocker in while reading, then choose from the contents |
| Look up a word in Wikipedia | While reading an EPUB, open the menu and choose **Look Up** |

### Before you rely on it

- [ ] Turn off your Wi-Fi and open one article, one manual and one map.
- [ ] Leave it unplugged for a week and note the battery drop. No one has published a battery life for this combination.
- [ ] Read the screen outdoors, and in the dark with a torch. It has no light of its own.
- [ ] Copy the finished card to a second card and store it separately.
- [ ] Charge it every three months.

### If something goes wrong

| Problem | Fix |
| --- | --- |
| Computer does not see the board | Hold BOOT while you plug it in. Try another cable, because some only charge |
| Blank screen or endless restarts | Install the firmware again and accept the erase. The card is not affected |
| New books are missing | Refresh the Library |
| Card is not detected | Reformat it as described in step 3, or try the card from the kit |
| Not enough memory for a dictionary | Build a smaller one with `--titles` |
| Mac says python is not found, or a module is missing | Run the two lines in step 4 that start with cd and source, then try again |
| Script cannot find your file | Drag the file onto the terminal window instead of typing its name |

### Limits

- **Testing:** The converter was tested on Wikipedia, a PDF manual, and current and 1961 USGS maps. Maps from the other sources were not tested. Nothing has been tried on a physical board, so convert one of each before a large batch. The case has not been printed. Its board space, screen window and depth match the clackups case, but its button and port openings were placed from photos.
- **Water and drops:** The case is not sealed or drop-rated.
- **Safety:** This is a reference, not a replacement for medical care or training. It has no GPS and cannot call for help.
- **Selling or sharing loaded cards:** Wikipedia text requires credit and the same license. Manuals, maps and books have their own terms.

## License

The files in this repository are under the [MIT License](LICENSE). Parts of the case follow the clackups design, which is also under the MIT License. Keep its [credit and license](case/NOTICE.md) with any copy of the case files.

The license does not cover the firmware, Wikipedia, manuals, maps or books that this guide links to. Each has its own terms.
