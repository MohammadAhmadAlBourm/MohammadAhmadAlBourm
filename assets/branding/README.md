# Profile artwork

Brand files used by the [profile README](../../README.md). The design source is the Mohammad Al Bourm brand kit, which is kept outside this repository.

| Folder | Contents | Origin |
|---|---|---|
| `logo/` | Horizontal logo for light and dark GitHub themes | Copied unchanged |
| `icons/` | Brand icons for light and dark GitHub themes | Copied unchanged |
| `banner/` | Header, with a narrow version for phones | Composed from the approved logo, arch illustration and wedge |
| `philosophy/` | Engineering principles panel, with a narrow version for phones | Composed |
| `badges/` | One stone per technology | Composed |
| `buttons/` | Contact buttons for light and dark GitHub themes | Composed |
| `source/` | The script that builds everything above | |

## Change something

Edit the text at the top of each section in `source/build.py`, then run:

```
pip install fonttools uharfbuzz
python assets/branding/source/build.py "<path to Mohammad-Al-Bourm-Brand-Kit>"
```

To add a technology, add one line to `BADGES` and one `<img>` to the profile README. If you change the wording of the banner or the philosophy panel, update its `alt` text too.
