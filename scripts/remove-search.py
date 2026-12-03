from pathlib import Path

root = Path("_site")
index = root / "index.html"
app = root / "app.js"
sw = root / "sw.js"
style = root / "style.css"

html = index.read_text(encoding="utf-8")
field = '<label class="field">Hae tai valitse lääke<input id="search" type="search" placeholder="Hae lääkkeen nimellä..." autocomplete="off"></label>'
assert field in html, "Search field not found in HTML"
html = html.replace(field, "")
weight_label = 'Paino <span>kg</span><input id="weight"'
assert weight_label in html, "Weight field label not found"
html = html.replace(weight_label, 'Paino <span class="required-mark" aria-label="pakollinen">*</span> <span>kg</span><input id="weight"', 1)
index.write_text(html, encoding="utf-8")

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
# Consolidate rounded and calculated dose results in two rows
start_marker = '<div class="resultgrid"><div class="tile"><span>Pyöristetty annos</span>'
start = js.index(start_marker)
assert start >= 0, "Original dose grid not found"
end_marker = '</div></div>' + '$' + '{overNote}'
end = js.index(end_marker, start)
assert end >= 0, "Original dose grid end not found"
old_grid = js[start:end + len('</div></div>')]
new_grid = """<div class="dosepairs"><div class="pairtile"><div class="pairlabel">Pyöristetty / laskennallinen annos</div><div class="pairvalue"><span class="${c.over?'red':''}">${fmt(c.actualPerKg,2)}</span> / <span class="calc">${fmt(c.idealPerKg,2)}</span> ${htmlEsc(c.unit)}</div></div><div class="pairtile"><div class="pairlabel">Pyöristetty / laskennallinen kokonaisannos</div><div class="pairvalue totalvalue"><span class="${c.over?'red':''}">${fmt(c.actualMg*(d.doseUnit==='ug'?1000:1),2)}</span> / <span class="calc">${fmt(c.theoreticalMg*(d.doseUnit==='ug'?1000:1),2)}</span> ${htmlEsc(d.doseUnit)}</div></div></div>"""
js = js.replace(old_grid, new_grid, 1)
app.write_text(js, encoding="utf-8")

css = style.read_text(encoding="utf-8")
css += """
.dosepairs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:13px 0}
.pairtile{min-width:0;padding:12px;background:var(--bg);border-radius:12px}
.pairlabel{font-size:clamp(11px,2.4vw,14px);color:var(--muted);margin-bottom:7px;font-weight:650}
.pairvalue{font-size:clamp(15px,3.8vw,21px);font-weight:750;line-height:1.35;font-variant-numeric:tabular-nums;color:var(--text);overflow-wrap:anywhere}
.totalvalue{font-size:clamp(16px,4vw,24px)}
.pairvalue .red{color:var(--red)!important;font-weight:850}
.pairvalue .calc{color:var(--text)}
"""
style.write_text(css, encoding="utf-8")

# Round syringe volumes to 0.01 ml, while keeping the unrounded calculation.
js = app.read_text(encoding="utf-8")
replacements = [
    ("Math.floor(unroundedMl*10+0.5+1e-10)/10", "Math.floor(unroundedMl*100+0.1+1e-9)/100"),
    ("underMeasurable:unroundedMl<0.1", "underMeasurable:unroundedMl<0.01"),
    ("Pyöristetty tilavuus · 0,1 ml", "Pyöristetty tilavuus · 0,01 ml"),
    ("fmt(c.roundedMl,1)", "fmt(c.roundedMl,2)"),
    ("alle 0,1 ml", "alle 0,01 ml"),
    ("0,1 ml:n mittaustarkkuus", "0,01 ml:n mittaustarkkuus"),
]
for old, new in replacements:
    assert old in js, f"Rounding source not found: {old}"
    js = js.replace(old, new)
app.write_text(js, encoding="utf-8")

# Simplify the medicine heading and prioritize dosage information visually.
js = app.read_text(encoding="utf-8")
old_subheading = '<p>' + '$' + '{htmlEsc(d.category)} · Excel-rivi ' + '$' + '{d.sourceRow}</p>'
assert old_subheading in js, "Excel source row subheading not found"
js = js.replace(old_subheading, "", 1)

start_marker = '<div class="infochips"><span class="chip">Annostelu: '
start = js.index(start_marker)
assert start >= 0, "Original dosage chips not found"
end = js.index('</div>', start)
assert end >= 0, "Dosage chips ending not found"
original_chips = js[start:end + len('</div>')]
new_chips = """<div class="infochips drug-meta"><span class="chip dosage-chip">Annostelu: ${htmlEsc(d.doseText||'—')}</span><span class="chip strength-chip">Vahvuus: ${htmlEsc(d.strength||'—')}</span>${d.maxAbsoluteMg!=null?'<span class="max-chip">(maksimiannos '+fmt(d.maxAbsoluteMg,2)+' mg)</span>':''}</div>"""
js = js.replace(original_chips, new_chips, 1)
# Hide only redundant source notes such as "max 15 mg" when the same
# absolute maximum is already displayed alongside the medicine details.
old_note = "if(d.note)sourceNotes+="
new_note = "if(d.note && !(d.maxAbsoluteMg!=null && /^max\\s*[\\d.,]+\\s*mg\\s*$/i.test(d.note.trim())))sourceNotes+="
assert old_note in js, "Source note rendering not found"
js = js.replace(old_note, new_note, 1)
app.write_text(js, encoding="utf-8")

css = style.read_text(encoding="utf-8")
css += """
.infochips.drug-meta{display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:8px}
.drug-meta .strength-chip{font-size:13px}
.drug-meta .dosage-chip{font-size:18px;font-weight:800;line-height:1.45}\n.drug-meta .max-chip{font-size:12px;font-weight:500;color:var(--muted);white-space:nowrap}
"""
style.write_text(css, encoding="utf-8")

css = style.read_text(encoding="utf-8")
css += """
.patientgrid label span.required-mark{color:#d00020 !important;font-size:19px;font-weight:900;margin-left:2px}
"""
style.write_text(css, encoding="utf-8")

# Allow direct keyboard entry of body weight, including Finnish decimal commas.
html = index.read_text(encoding="utf-8")
old_input = 'id="weight" inputmode="decimal" type="number" min="0" step="0.1"'
new_input = 'id="weight" inputmode="decimal" type="text" autocomplete="off"'
assert old_input in html, "Weight number input not found"
index.write_text(html.replace(old_input, new_input, 1), encoding="utf-8")

js = app.read_text(encoding="utf-8")
old_weight = "const weight=()=>Number($('weight').value);"
new_weight = "const weight=()=>Number($('weight').value.trim().replace(',', '.'));"
assert old_weight in js, "Weight parser not found"
app.write_text(js.replace(old_weight, new_weight, 1), encoding="utf-8")

service_worker = sw.read_text(encoding="utf-8")
assert "lasten-laakelaskuri-v01" in service_worker
sw.write_text(service_worker.replace("lasten-laakelaskuri-v01", "lasten-laakelaskuri-v16"), encoding="utf-8")
