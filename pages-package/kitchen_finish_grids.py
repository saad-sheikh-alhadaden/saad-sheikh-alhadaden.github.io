"""Install the approved kitchen finish revision."""
import json
import struct
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
from zlib import decompress

class KitchenFinishGrids:
    def __init__(self, package):
        data = b"".join(p.read_bytes() for p in sorted((package / "kitchen-finish-grids").glob("bundle.part*")))
        with ZipFile(BytesIO(data)) as bundle:
            self.link_rows = json.loads(bundle.read("link-updates.json"))
            self.web_pages = {int(n): bundle.read(f"{n}-finish-grid.webp") for n in self.link_rows}
            self.delta = bundle.read("bulk-finish.delta-zlib")
            self.sha = bundle.read("pdf-sha256.txt").decode("ascii").strip()
        assert self.web_pages and all(1 <= n <= 82 for n in self.web_pages)

    def install_reader(self, catalogue):
        for page, data in self.web_pages.items():
            (catalogue / "kitchen-collection" / f"{page}-finish-grid.webp").write_bytes(data)
        path = catalogue / "fullscreen-book.js"
        js = path.read_text(encoding="utf-8")
        marker = "const paper=new Audio"
        pointer = " if(edition===editions.kitchen"
        assert js.count(marker) == 1 and pointer in js
        links = "\n".join(f"kitchenLinks[{n-1}]={json.dumps(self.link_rows[str(n)], separators=(',',':'), ensure_ascii=False)};"
                          for n in sorted(self.web_pages))
        select = f" if(edition===editions.kitchen&&{list(sorted(self.web_pages))}.includes(page))return edition.folder+'/'+page+'-finish-grid.webp';"
        js = js.replace(marker, links + "\n" + marker, 1)
        js = js.replace(pointer, select + "\n" + pointer, 1)
        path.write_text(js.replace("?v=arc-gray", "?v=all-mixer-colors"), encoding="utf-8")

    def pdf(self, source):
        data = decompress(self.delta)
        p, out = 0, bytearray()
        while p < len(data):
            if data[p] == 0:
                offset, size = struct.unpack_from(">II", data, p + 1)
                assert offset + size <= len(source)
                out.extend(source[offset:offset+size])
                p += 9
            elif data[p] == 1:
                size, = struct.unpack_from(">I", data, p + 1)
                assert p + 5 + size <= len(data)
                out.extend(data[p+5:p+5+size])
                p += 5 + size
            else:
                raise ValueError("Invalid Kitchen Collection revision")
        assert len(out) <= 25 * 1024 * 1024 and sha256(out).hexdigest() == self.sha
        return bytes(out)
