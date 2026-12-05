#!/bin/bash
H=/Users/Apple/Work/Aspose/GitHub/conholdate-blogs/health-and-recovery; B=/private/tmp/claude-503/s/687805705389/scratchpad/b
P() { "$H/.venv/bin/python" "$H/scripts/ops/render_rev.py" "$@" 2>&1 | tail -1; }
C=/Users/Apple/Work/Aspose/GitHub/blog.conholdate.com-PROD/conholdate-blog; G=/Users/Apple/Work/Aspose/GitHub/blog.groupdocs.cloud-PROD/groupdocs-cloud-blog; A=/Users/Apple/Work/Aspose/GitHub/blog.aspose.cloud-PROD/aspose-cloud-blog; K=/Users/Apple/Work/Aspose/GitHub/blog.conholdate.cloud-PROD/blog.conholdate.cloud
GC=content/GroupDocs.Cloud/comparison/2025-08-20-compare-word-documents-using-csharp; T=content/Conholdate.Total/total
P $G content/GroupDocs.Cloud/conversion/2026-08-24-csv-to-jpg-conversion-in-python-quick-guide-for-developers --rev dee72c63^ --out $B/gd-fence --port 8802
P $G content/GroupDocs.Cloud/conversion/2025-12-24-convert-doc-to-html-with-csharp --rev 8c78679f^ --out $B/gd-escape --port 8803
P $G $GC --rev e581ca80^ --out $B/gd-cover --port 8804
P $G $GC --rev cc9ca113^ --out $B/gd-template --port 8805
P $C $T/2025-10-17-convert-html-to-bmp-in-java --rev 1f806a91^ --out $B/ch-garbled --port 8806
P $C $T/2025-09-12-merge-excel-files-in-csharp --rev 3832d94d^ --out $B/ch-cover --port 8807
P $C $T/2025-03-04-convert-cdr-to-psd-in-java --rev c49b7358^ --out $B/ch-untrans --port 8808
P $C $T/2025-07-02-view-stl-files-online --rev 5707bb85^ --out $B/ch-shortcode --port 8809
P $C $T/2021-09-18-create-encrypted-zip-files-using-csharp --rev adc1337b^ --out $B/ch-cut --port 8810
P $K content/Conholdate.Cloud/total/2025-07-08-manipulate-pdf-documents --rev 6217d42^ --out $B/cc-lang --port 8811
P $A content/Aspose.Cloud/cells/2025-07-15-spreadsheet-cleaning-api-excel-spaces-line-breaks-fix --rev HEAD --out $B/ac-cr-after --port 8812
