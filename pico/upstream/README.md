# Upstream picom8 images

These are the official per-SoC RP2040 firmware images from **picom8** (by
Elcomsoft), distributed publicly in `checkm8-pico.zip` from
[LukeZGD/Legacy-iOS-Kit-Keys](https://github.com/LukeZGD/Legacy-iOS-Kit-Keys).

They are kept here unmodified so that:
- users can compare / fall back to a single-SoC image;
- `merge/make_picom8_allinone.py` can reproduce `../picom8-allinone-v1.1.uf2`
  bit-for-bit.

These binaries are **not** covered by this repository's MIT license.

| File | SHA-256 |
|---|---|
| `8940.uf2` | `f6a10409dcc3d6cc11fc99fd0e641ad0b7681147fdb34bbab852de3259a879f9` |
| `8942.uf2` | `d410deb88e28c5397a7ab5cfb4f39d68fa2b49fccf30acc812478c8afeda6650` |
| `8945.uf2` | `0772246c60ffa6d53aecfac5b2f47585d8af361a9974c88e832227852e63abe0` |

Rebuild the merged image (requires Python 3):

```sh
python3 ../merge/make_picom8_allinone.py . ../picom8-allinone.uf2
```

Expected SHA-256 of the result: `130d80f6f7ae976573e7ae950e591220b8d833ccbd2e3818a00fdd98fa7ffe1b`.
