from pathlib import Path

root = Path("_site")
index = root / "index.html"
app = root / "app.js"
sw = root / "sw.js"
style = root / "style.css"

html = index.read_text(encoding="utf-8")
field = '<label class="field">Hae tai valitse lääke<input id="search" type="search" placeholder="Hae lääkkeen nimellä..." autocomplete="off"></label>'
assert field in html, "Search field not found in HTML"
index.write_text(html.replace(field, ""), encoding="utf-8")

js = app.read_text(encoding="utf-8")
old = "const q=$('search').value.toLocaleLowerCase('fi').trim();"
assert old in js, "Search handling not found"
js = js.replace(old, "")
old = "&&d.name.toLocaleLowerCase('fi').includes(q)"
assert old in js, "Search filter not found"
js = js.replace(old, "")
old = "$('search').addEventListener('input',selectDrug);"
assert old in js, "Search listener not found"
js = js.replace(old, "")
app.write_text(js, encoding="utf-8")

css = style.read_text(encoding="utf-8")
old_size = "font-size:clamp(54px,14vw,92px)"
new_size = "font-size:clamp(18px,4.6vw,28px)"
assert old_size in css, "YLI warning CSS size not found"
css = css.replace(old_size, new_size)
old_volume = ".mainvol{font-size:clamp(39px,10vw,57px)"
assert old_volume in css, "Main calculated volume size not found"
css = css.replace(old_volume, ".mainvol{font-size:clamp(26px,6.8vw,38px)")
old_color = ".over .mainvol{color:var(--red)}"
assert old_color in css, "Overdose volume rule not found"
css = css.replace(old_color, ".mainvol,.over .mainvol{color:var(--accent)}")
# Keep the calculated volumes/doses blue even if an overdose warning is shown.
# YLI!!! itself remains red and prominent.
css += """
.dosebox .mainvol, .dosebox.over .mainvol,
.resultgrid .tile strong.red { color:#1268bf !important; }
[data-theme=dark] .dosebox .mainvol,
[data-theme=dark] .dosebox.over .mainvol,
[data-theme=dark] .resultgrid .tile strong.red { color:#83baff !important; }
"""
# Make the exact calculated volume under the blue rounded volume easier to read.
# Keep the rounded value and YLI warning styles unchanged.
css += """
.dosebox .small { font-size:17px; font-weight:650; line-height:1.45; margin-top:5px; }
.dosebox .dosecaption { font-size:15px; line-height:1.4; }
"""
style.write_text(css, encoding="utf-8")

# Show per-kilogram dose values at a practical two-decimal precision,
# without changing any underlying calculations or overdose detection.
js = app.read_text(encoding="utf-8")
old_actual = "fmt(c.actualPerKg,4)"
old_ideal = "fmt(c.idealPerKg,4)"
assert old_actual in js and old_ideal in js, "Dose result formatting not found"
js = js.replace(old_actual, "fmt(c.actualPerKg,2)")
js = js.replace(old_ideal, "fmt(c.idealPerKg,2)")
app.write_text(js, encoding="utf-8")

service_worker = sw.read_text(encoding="utf-8")
assert "lasten-laakelaskuri-v01" in service_worker
sw.write_text(service_worker.replace("lasten-laakelaskuri-v01", "lasten-laakelaskuri-v06"), encoding="utf-8")
