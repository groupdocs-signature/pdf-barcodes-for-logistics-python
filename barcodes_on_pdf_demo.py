# Topic: Sign PDF pages with barcodes for real-life tasks - parcel tracking, retail product codes, per-page contract
# tracking and warehouse labels. Uses GroupDocs.Signature for Python via .NET with different barcode types, sizes,
# colours, rotation, borders and page selection. All names and numbers in this sample are fictional (GS1 in-store prefix 2).

import os
import sys

import groupdocs.signature as gs
from groupdocs.pydrawing import Color
from groupdocs.signature import Signature
from groupdocs.signature.domain import (
    Background,
    BarcodeTypes,
    Border,
    CodeTextAlignment,
    DashStyle,
    Padding,
    SignatureFont,
)
from groupdocs.signature.options import BarcodeSearchOptions, BarcodeSignOptions, PagesSetup

DOCS = "documents"
RESULT = "Result"

BRAND_BLUE = Color.from_argb(31, 78, 121)

TRACKING_NUMBER = "SPX447120938810"
SSCC = "(00)020012340000004176"
EAN13 = "200123400002"   # 12 digits, the check digit (4) is added by the library
UPC_A = "20012340005"    # 11 digits, check digit 7 is added
ITF14 = "1200123400002"  # 13 digits, check digit 1 is added
CONTRACT_ID = "CTR-2026-0042"


def apply_license() -> None:
    # Point this at your .lic file to remove evaluation limits.
    # Get a free temporary licence: https://purchase.groupdocs.com/temporary-license
    license_path = "REPLACE_WITH_YOUR_LICENSE_PATH"
    if os.path.exists(license_path):
        gs.License().set_license(license_path)
        print("[license] applied")
    else:
        print("[license] no licence set - running in evaluation mode")


def report(case_name: str, count: int, output: str) -> None:
    print(f"{case_name}: {count} barcode(s) -> {output}")


def make_font(size: float, bold: bool = False) -> SignatureFont:
    """
    Creates the Arial font used for the human-readable text under a barcode.

    Remarks:
        SignatureFont sets the family, size and weight of the code text that CodeTextAlignment.BELOW prints
        under the bars. One helper keeps all labels in the same family.
    """
    font = SignatureFont()
    font.family_name = "Arial"
    font.size = size
    font.bold = bold
    return font


def add_tracking_barcodes_to_shipping_label(source_path: str, output_path: str) -> int:
    """
    Adds a large Code 128 tracking barcode and a GS1-128 SSCC barcode to a parcel shipping label.

    Remarks:
        Carriers scan labels from a distance, so both codes are wide and tall, with the human-readable number
        printed below the bars (CodeTextAlignment.BELOW) in a set SignatureFont.
        The SSCC uses BarcodeTypes.GS1_CODE128; its text is written in the "(AI)value" form, here
        application identifier 00.
    """
    with Signature(source_path) as signature:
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


def add_retail_barcodes_to_product_sheet(source_path: str, output_path: str) -> int:
    """
    Adds an EAN-13 code for Europe and a UPC-A code for North America to a retail product data sheet.

    Remarks:
        Retail codes have a fixed shape, so each one gets a fixed width/height and an exact left/top inside
        its frame on the sheet. The EAN-13 is printed in the brand colour with fore_color; the UPC-A stays
        black. Only the data digits are passed: the check digit is calculated and printed by the library.
    """
    with Signature(source_path) as signature:
        ean = BarcodeSignOptions(EAN13, BarcodeTypes.EAN13)
        ean.left = 70
        ean.top = 605
        ean.width = 185
        ean.height = 115
        ean.fore_color = BRAND_BLUE
        ean.code_text_alignment = CodeTextAlignment.BELOW
        ean.font = make_font(12)

        upc = BarcodeSignOptions(UPC_A, BarcodeTypes.UPCA)
        upc.left = 318
        upc.top = 605
        upc.width = 228
        upc.height = 115
        upc.fore_color = Color.black
        upc.code_text_alignment = CodeTextAlignment.BELOW
        upc.font = make_font(12)

        return len(signature.sign(output_path, [ean, upc]).succeeded)


def add_page_tracking_barcodes(source_path: str, output_path: str) -> int:
    """
    Adds a page tracking barcode with its own text to each page of a contract and an archive barcode to the last page.

    Remarks:
        One BarcodeSignOptions per page with page_number gives every page a different Code 39 text
        (contract id plus page number), so a scanned page can be matched back to its document. These small
        header codes have no printed text (CodeTextAlignment.NONE). The archive code uses PagesSetup with
        last_page = True, which works for any page count.
    """
    with Signature(source_path) as signature:
        page_count = signature.get_document_info().page_count

        options = []
        for page in range(1, page_count + 1):
            page_code = BarcodeSignOptions(f"{CONTRACT_ID}-P{page}", BarcodeTypes.CODE39)
            page_code.page_number = page
            page_code.left = 395
            page_code.top = 78
            page_code.width = 160
            page_code.height = 34
            page_code.code_text_alignment = CodeTextAlignment.NONE
            options.append(page_code)

        last_page = PagesSetup()
        last_page.last_page = True

        archive = BarcodeSignOptions(f"ARCH-{CONTRACT_ID}", BarcodeTypes.CODE128)
        archive.pages_setup = last_page
        archive.left = 40
        archive.top = 590
        archive.width = 340
        archive.height = 70
        archive.code_text_alignment = CodeTextAlignment.BELOW
        archive.font = make_font(12)
        options.append(archive)

        return len(signature.sign(output_path, options).succeeded)


def add_warehouse_barcodes_to_pick_list(source_path: str, output_path: str) -> int:
    """
    Adds warehouse barcodes to a pick list: an ITF-14 case code, a framed Code 93 bin code and an order code
    turned 90 degrees along the left margin.

    Remarks:
        ITF-14 is the usual code on outer cartons. The bin code gets a dashed Border, a light Background and
        inner_margins, so pickers spot it fast. The order code uses rotation_angle = 90 to fit the narrow
        margin and transparency so it stays in the background.
    """
    with Signature(source_path) as signature:
        # ITF-14 draws a bearer frame; keep it low (measured: 56 is fine, 60 and more turns solid black).
        case_code = BarcodeSignOptions(ITF14, BarcodeTypes.ITF14)
        case_code.left = 130
        case_code.top = 410
        case_code.width = 200
        case_code.height = 56
        case_code.code_text_alignment = CodeTextAlignment.NONE

        bin_border = Border()
        bin_border.visible = True
        bin_border.color = BRAND_BLUE
        bin_border.weight = 1.5
        bin_border.dash_style = DashStyle.DASH
        bin_background = Background()
        bin_background.color = Color.from_argb(234, 241, 248)

        bin_code = BarcodeSignOptions("A-12-03", BarcodeTypes.CODE93)
        bin_code.left = 100
        bin_code.top = 592
        bin_code.width = 260
        bin_code.height = 76
        bin_code.fore_color = BRAND_BLUE
        bin_code.code_text_alignment = CodeTextAlignment.BELOW
        bin_code.font = make_font(12, bold=True)
        bin_code.border = bin_border
        bin_code.background = bin_background
        bin_code.inner_margins = Padding(6)

        order_code = BarcodeSignOptions("SO-2026-77104", BarcodeTypes.CODE128)
        order_code.left = 10
        order_code.top = 360
        order_code.width = 220
        order_code.height = 46
        order_code.rotation_angle = 90
        order_code.transparency = 0.25
        order_code.code_text_alignment = CodeTextAlignment.NONE

        return len(signature.sign(output_path, [case_code, bin_code, order_code]).succeeded)


def read_barcodes(signed_path: str) -> int:
    """
    Finds all barcodes in a signed document and prints the page, type and text of each.

    Remarks:
        Uses BarcodeSearchOptions with all_pages. This is how a scanning or archive system can read the codes
        back to check a label or sort scanned contract pages. Returns the number of barcodes found.
    """
    with Signature(signed_path) as signature:
        options = BarcodeSearchOptions()
        options.all_pages = True

        found = signature.search([options]).signatures
        print(f"{os.path.basename(signed_path)}: {len(found)} barcode(s) found")
        for code in found:
            print(f"  page {code.page_number}, {code.encode_type.type_name}: {code.text}")

        return len(found)


def main() -> int:
    os.makedirs(RESULT, exist_ok=True)
    apply_license()

    label = os.path.join(DOCS, "shipping-label.pdf")
    product_sheet = os.path.join(DOCS, "product-sheet.pdf")
    contract = os.path.join(DOCS, "contract.pdf")
    pick_list = os.path.join(DOCS, "pick-list.pdf")

    for path in (label, product_sheet, contract, pick_list):
        if not os.path.exists(path):
            print(f"Missing input: {os.path.abspath(path)}", file=sys.stderr)
            return 1

    signed_label = os.path.join(RESULT, "shipping-label-with-barcodes.pdf")
    signed_sheet = os.path.join(RESULT, "product-sheet-with-ean-upc.pdf")
    signed_contract = os.path.join(RESULT, "contract-with-page-tracking.pdf")
    signed_pick_list = os.path.join(RESULT, "pick-list-with-warehouse-barcodes.pdf")

    report("Shipping label: Code 128 tracking + GS1-128 SSCC",
           add_tracking_barcodes_to_shipping_label(label, signed_label), signed_label)
    report("Product sheet: EAN-13 + UPC-A",
           add_retail_barcodes_to_product_sheet(product_sheet, signed_sheet), signed_sheet)
    report("Contract: Code 39 per page + archive code on last page",
           add_page_tracking_barcodes(contract, signed_contract), signed_contract)
    report("Pick list: ITF-14, Code 93, rotated order code",
           add_warehouse_barcodes_to_pick_list(pick_list, signed_pick_list), signed_pick_list)

    print()
    label_codes = read_barcodes(signed_label)
    page_codes = read_barcodes(signed_contract)
    warehouse_codes = read_barcodes(signed_pick_list)

    # Evaluation mode truncates decoded texts and may skip codes, so only check that each file has codes.
    return 0 if label_codes > 0 and page_codes > 0 and warehouse_codes > 0 else 2


if __name__ == "__main__":
    sys.exit(main())
