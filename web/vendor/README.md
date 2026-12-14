# Bundled third-party libraries

The web version serves these files itself, so it needs no CDN and sends nothing to third parties.
They keep their own licenses, which are included in each folder. vcode2bar's own licence
(LGPL-3.0-only) doesn't apply to them.

| Folder | Library | Version | License | Files (unmodified from the npm package) | Used for |
|---|---|---|---|---|---|
| `zxing-wasm/` | [zxing-wasm](https://github.com/Sec-ant/zxing-wasm) (ZXing-C++ compiled to WebAssembly) | 3.1.9 | MIT (ZXing-C++: Apache-2.0; the writer's Zint backend: BSD-3-Clause, `LICENSE.zint`) | `dist/iife/reader/index.js` → `zxing-reader.iife.js`, `dist/reader/zxing_reader.wasm`, `dist/iife/writer/index.js` → `zxing-writer.iife.js`, `dist/writer/zxing_writer.wasm` | reading barcodes and QR codes from photos, scans, PDFs and the camera; the writer only when an EPC QR code is saved |
| `pdfjs/` | [PDF.js](https://github.com/mozilla/pdf.js) (`pdfjs-dist`) | 6.5.438 | Apache-2.0 | `build/pdf.min.mjs`, `build/pdf.worker.min.mjs` | reading invoice PDFs (text layer and page images) |

The npm integrity hashes (sha512) were checked when downloading:

- zxing-wasm 3.1.9: `sha512-JcAPYEebzxAg739eg3d3x9CQEFFDL/kjeFExjAT976w2ULqdOz5spxSZhi+QC/Ge8vF6Q8jGHhNsjGtoNSeu/Q==`
- pdfjs-dist 6.5.438: `sha512-vg8Pw1x+AFKy4AMDvhuWl5cOYV8d698UoEANoFFhc79hqXDnZQqnOXoxw3HG907WHOg1JYOvLhP756boddFxpA==`

To update, download the new package tarballs from registry.npmjs.org, check their integrity,
copy the same files, update this table, and run the web tests (`web/tests/`).
