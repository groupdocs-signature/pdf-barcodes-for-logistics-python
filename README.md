# Barcodes on Shipping, Retail and Warehouse PDFs in Python

[![Product Page](https://img.shields.io/badge/Product%20Page-2865E0?style=for-the-badge&logo=appveyor&logoColor=white)](https://products.groupdocs.com/signature/python-net/)
[![Docs](https://img.shields.io/badge/Docs-2865E0?style=for-the-badge&logo=Hugo&logoColor=white)](https://docs.groupdocs.com/signature/python-net/)
[![Blog](https://img.shields.io/badge/Blog-2865E0?style=for-the-badge&logo=WordPress&logoColor=white)](https://blog.groupdocs.com/categories/groupdocs.signature-product-family/)
[![Free Support](https://img.shields.io/badge/Free%20Support-2865E0?style=for-the-badge&logo=Discourse&logoColor=white)](https://forum.groupdocs.com/c/signature/13)
[![Temporary License](https://img.shields.io/badge/Temporary%20License-2865E0?style=for-the-badge&logo=rocket&logoColor=white)](https://purchase.groupdocs.com/temp-license/100124)

## Quick Start

```bash
pip install -r requirements.txt
python barcodes_on_pdf_demo.py
```

Four signed documents land in `Result/`, and the console prints every code that was written and
then read back, with its page, symbology and text.

## What You Will Learn

Barcode signing is a GroupDocs.Signature capability for Python via .NET that draws a linear
barcode of a chosen symbology onto a page of an existing document, with the human-readable text,
colours and frame you ask for. This repository shows seven symbologies across four documents that
move goods and paper: a parcel shipping label, a retail product data sheet, a multi-page contract
and a warehouse pick list.

The symbology is never a free choice - it is set by whoever scans the code - so the examples are
organised by who does the scanning rather than by API surface.

## About This Repository

Five documented methods: four that add codes and one that reads every code back out of a signed
file. Code 128 and GS1-128 go on the carrier label, EAN-13 and UPC-A on the retail sheet, Code 39
per page plus a Code 128 archive code on the contract, and ITF-14 with Code 93 and a rotated
Code 128 on the pick list.

Everything was run with GroupDocs.Signature for Python via .NET 26.12.0. All tracking numbers,
article numbers and contract ids are fictional, using GS1 in-store prefix 2.

This is the Python port of a .NET sample published on 11.12.2026; the two produce the same
documents, and the differences are all in how the options objects are assembled.

## Key Features

### What the library does here

- **Seven symbologies** from one options class, selected with `BarcodeTypes`
- **Check digits computed for you** on EAN-13, UPC-A and ITF-14 - pass the data digits only
- **Code text control** through `code_text_alignment` and a `SignatureFont`
- **Page addressing** by number, by `PagesSetup` rule, or across all pages
- **Read-back** with `BarcodeSearchOptions`, returning the detected symbology per hit

### What this repository demonstrates

How to pick the symbology per scanner, print or suppress the readable text, style a code so a
human finds it fast, rotate one into a narrow margin, give every page of a contract its own code,
and confirm the result by decoding it.

## Prerequisites

- Python 3 with pip; the GroupDocs wheel caps below the newest CPython
- `groupdocs-signature-net` 26.12.0, the only entry in `requirements.txt`
- The font Arial for the printed code text; on a bare Linux image install it first
- Optional licence: evaluation mode accepts documents of up to 2 pages, which covers every input
  here except the contract

## Repository Structure

```
pdf-barcodes-for-logistics-python/
|
├── barcodes_on_pdf_demo.py     make_font plus five methods and main()
├── requirements.txt            groupdocs-signature-net 26.12.0
└── documents/
    ├── shipping-label.pdf      parcel label with room for two wide codes
    ├── product-sheet.pdf       retail sheet with two framed areas
    ├── contract.pdf            multi-page agreement
    └── pick-list.pdf           warehouse pick list
```

### File Overview

- `barcodes_on_pdf_demo.py` - one module. `make_font` builds the Arial `SignatureFont` the labels
  share; the four signing methods each target one document; `read_barcodes` decodes a signed file.
- `documents/` - the fictional inputs. Outputs go to `Result/`, which is gitignored because every
  run rewrites it.

## Implementation Examples

### Example 1: carrier codes on a shipping label

```python
tracking = BarcodeSignOptions(TRACKING_NUMBER, BarcodeTypes.CODE128)
tracking.left = 70
tracking.top = 320
tracking.width = 455
tracking.height = 130
tracking.code_text_alignment = CodeTextAlignment.BELOW
tracking.font = make_font(14, bold=True)

sscc = BarcodeSignOptions(SSCC, BarcodeTypes.GS1_CODE128)
sscc.left = 70
sscc.top = 505
sscc.width = 455
sscc.height = 125
sscc.code_text_alignment = CodeTextAlignment.BELOW
sscc.font = make_font(11)

return len(signature.sign(output_path, [tracking, sscc]).succeeded)
```

Both codes are wide and tall because carriers scan from a distance, and both print their number
under the bars so a human can read it out. The SSCC text is written in the `(AI)value` form, here
`(00)020012340000004176` for application identifier 00; the parentheses belong in the string.

### Example 2: retail codes and computed check digits

```python
ean = BarcodeSignOptions(EAN13, BarcodeTypes.EAN13)
ean.left = 70
ean.top = 605
ean.width = 185
ean.height = 115
ean.fore_color = BRAND_BLUE
ean.code_text_alignment = CodeTextAlignment.BELOW
ean.font = make_font(12)

upc = BarcodeSignOptions(UPC_A, BarcodeTypes.UPCA)
upc.fore_color = Color.black
```

`EAN13` holds 12 digits and `UPC_A` 11: the check digit is calculated by the library and printed
with the number, so the modulo arithmetic everybody copies from a forum post is not your problem.
Retail symbologies have a defined shape, which is why both get exact sizes and coordinates inside
the frames printed on the sheet.

### Example 3: a code per page, and one by rule

```python
page_count = signature.get_document_info().page_count

options = []
for page in range(1, page_count + 1):
    page_code = BarcodeSignOptions(f"{CONTRACT_ID}-P{page}", BarcodeTypes.CODE39)
    page_code.page_number = page
    page_code.left = 395
    page_code.top = 78
    page_code.code_text_alignment = CodeTextAlignment.NONE
    options.append(page_code)

last_page = PagesSetup()
last_page.last_page = True

archive = BarcodeSignOptions(f"ARCH-{CONTRACT_ID}", BarcodeTypes.CODE128)
archive.pages_setup = last_page
archive.code_text_alignment = CodeTextAlignment.BELOW
archive.font = make_font(12)
options.append(archive)
```

Each page carries a different text, so a scanned stack can be sorted back into documents with the
page order intact. `get_document_info().page_count` drives the loop; the header codes print no
text at all. The archive code is placed by rule rather than by number, so it still lands on the
final page when the contract template grows.

### Example 4: warehouse codes, one of them rotated

```python
# ITF-14 draws a bearer frame; keep it low (measured: 56 is fine, 60 and more
# turns solid black).
case_code = BarcodeSignOptions(ITF14, BarcodeTypes.ITF14)
case_code.height = 56
case_code.code_text_alignment = CodeTextAlignment.NONE

bin_border = Border()
bin_border.visible = True
bin_border.color = BRAND_BLUE
bin_border.weight = 1.5
bin_border.dash_style = DashStyle.DASH

bin_code = BarcodeSignOptions("A-12-03", BarcodeTypes.CODE93)
bin_code.border = bin_border
bin_code.inner_margins = Padding(6)
```

The ITF-14 height is the one measured surprise in this sample: at its width of 200 the bearer
frame fills in at a height of 60 and above and the code prints as a dark block that does not scan,
while 56 renders correctly (at a width of 160 those heights were fine). The bin
code has the opposite requirement, since a picker has to spot it, so it gets a dashed border, a
light background and an inner margin for the quiet zone. The order code, not shown, is rotated 90
degrees into the left margin with `rotation_angle` and dimmed with `transparency`.

### Example 5: reading everything back

```python
options = BarcodeSearchOptions()
options.all_pages = True

found = signature.search([options]).signatures
for code in found:
    print(f"  page {code.page_number}, {code.encode_type.type_name}: {code.text}")
```

`search` takes a list and returns a result object, so the hits come from `.signatures`.
`encode_type.type_name` names the symbology that was detected and `text` is the decoded content.
For EAN-13 and UPC-A it holds the data digits you passed, without the check digit.

## What is different from the .NET version?

Only the assembly. Properties are snake_case, enum members are upper case (`CODE128`,
`GS1_CODE128`, `BELOW`, `NONE`), colours come from `groupdocs.pydrawing.Color`, objects are built
field by field, and `sign` and `search` both take lists. The symbologies, the sizes and the
measured ITF-14 limit are identical, because the engine underneath is the same.

## Best Practices

Size before data: height and quiet zone cause more scan failures than wrong digits, and the test
is a printed page rather than a PDF viewer.

Let the library add check digits, and pass only the data digits - 12 for EAN-13, 11 for UPC-A, 13
for ITF-14.

Keep one font helper. `make_font` exists so every label shares a family and weight; scattering
`SignatureFont` construction across methods is how labels drift apart.

Check the count `sign` returns for every document, and read one document per batch back. I kept
both steps when porting this sample. Neither is a scanner test: the count does not catch a code
placed off the page, and the GroupDocs reader is more tolerant than a phone, so also scan one
printed page when sizes change.

## Related Resources

For more about barcodes with GroupDocs.Signature for Python via .NET:

* **Which Barcode Type for Which Job, in Python** - the same build with the symbology choices
  explained:
  [Read the article](https://blog.groupdocs.com/signature/barcodes-on-pdf-shipping-retail-warehouse-python-net/)

* **Barcodes on Shipping, Retail and Warehouse PDFs: Step-by-Step** - the five methods with the
  considerations for each:
  [Read the article](https://docs.groupdocs.com/signature/python-net/use-cases/barcodes-on-pdf-shipping-retail-warehouse/)

* **The Same Build in C#** - the .NET version of this repository:
  [Read the article](https://docs.groupdocs.com/signature/net/use-cases/barcodes-on-pdf-shipping-retail-warehouse/)

* **eSign a Document with a Barcode Signature in Python** - the full `BarcodeSignOptions` surface:
  [Read the article](https://docs.groupdocs.com/signature/python-net/esign-document-with-barcode-signature/)

* **Search for Barcode e-Signatures** - reading codes out of a finished document:
  [Read the article](https://docs.groupdocs.com/signature/python-net/search-for-barcode-e-signatures/)

* **Generate a Barcode and Sign a Document Using Python** - the short introduction to the same API:
  [Read the article](https://docs.groupdocs.com/signature/python-net/how-to-generate-barcode-and-sign-document-using-python/)

## Keywords

`barcode pdf python`, `barcode python`, `groupdocs signature`, `code 128`, `gs1-128`, `sscc`,
`ean-13`, `upc-a`, `itf-14`, `code 39`, `code 93`, `check digit`, `shipping label barcode`,
`retail barcode`, `warehouse barcode`, `page tracking barcode`, `pages_setup`, `barcode search`,
`code_text_alignment`, `python via .net`

## Support

For technical support, visit:
- [Free Support Forum](https://forum.groupdocs.com/c/signature/13)
- [Product Documentation](https://docs.groupdocs.com/signature/python-net/)
- [API Reference](https://reference.groupdocs.com/signature/python-net/)
- [Get Temporary License](https://purchase.groupdocs.com/temp-license/100124)
