// Look of the book: colors, pages, boxes, code and pictures.
#import "parts.typ": parts

#let night = rgb("#070b0d")
#let green = rgb("#0a7a43")
#let bright = rgb("#3dff8b")
#let red = rgb("#c2123a")
#let blue = rgb("#0b6aa8")
#let gray = rgb("#5a6b6e")
#let pale = rgb("#f1f5f3")
#let soft = rgb("#c9d8d2")
#let mono = ("JetBrains Mono", "Menlo")
#let sans = ("Atkinson Hyperlegible", "Menlo")

// Week that stands at the top of the page.
#let running = state("running", none)

// Settings for the whole book.
#let book(body) = {
  set document(title: "C From Zero (Mac Edition)", author: "Kevin Thomas")
  set page(width: 8.5in, height: 11in, margin: (inside: 0.9in, outside: 0.75in, top: 0.9in, bottom: 0.85in),
    header: context {
      set text(9pt, fill: gray)
      let old = running.get()
      let starts = query(heading.where(level: 1)).any(it => it.location().page() == here().page())
      if old != none and not starts [Week #old.at(0) #h(1fr) #old.at(1)]
    },
    footer: context { set text(9pt, fill: gray); align(center, counter(page).display()) })
  set text(font: sans, size: 11.5pt, lang: "en", fill: rgb("#14191a"))
  set par(leading: 0.78em, spacing: 1.15em)
  show raw: set text(font: mono, size: 1.02em, features: (calt: 0))
  show heading.where(level: 2): it => block(above: 1.9em, below: 0.9em, sticky: true, text(18pt, weight: "bold", fill: green, it.body))
  show heading.where(level: 3): it => block(above: 1.4em, below: 0.7em, sticky: true, text(13.5pt, weight: "bold", it.body))
  show heading.where(level: 4): it => block(above: 1.3em, below: 0.6em, sticky: true, text(11.5pt, weight: "bold", it.body))
  show heading.where(level: 5): it => block(above: 1.1em, below: 0.6em, sticky: true, text(11.5pt, weight: "bold", fill: gray, it.body))
  set table(stroke: 0.6pt + rgb("#c5d0cc"), inset: 6.5pt)
  show table: set text(9.8pt)
  show table: set par(leading: 0.62em)
  show link: it => if type(it.dest) == str { text(fill: blue, it) } else { it }
  show figure.caption: set text(10pt, fill: gray)
  set list(marker: text(fill: green, sym.triangle.filled.small.r), spacing: 0.85em)
  set enum(spacing: 0.85em)
  body
}

// First page of a week, with the goals.
#let chapter(number, title, line, goals) = {
  pagebreak(weak: true)
  running.update((number, title))
  block(width: 100%, fill: night, radius: 6pt, inset: 22pt, {
    set text(fill: white)
    grid(columns: (1fr, 92pt), column-gutter: 18pt, align: (left + horizon, right + horizon),
      {
        text(12pt, font: mono, fill: bright)[WEEK #number]
        v(4pt)
        show heading: it => text(29pt, weight: "bold", it.body)
        heading(level: 1, title)
        v(2pt)
        text(13pt, fill: soft, line)
      },
      image("logo.svg", width: 90pt))
  })
  if goals.len() > 0 {
    block(width: 100%, inset: (x: 4pt, y: 6pt), {
      text(weight: "bold", fill: green)[At the end of this week you can:]
      list(..goals)
    })
  }
}

// A heading of the back of the book.
#let extra(title) = {
  pagebreak(weak: true)
  running.update(none)
  block(below: 1.4em, { show heading: it => text(28pt, weight: "bold", it.body); heading(level: 1, title) })
}

// Page between two parts of the book.
#let part-page(number, title) = {
  running.update(none)
  page(fill: night, header: none, footer: none, align(center + horizon, {
    text(16pt, font: mono, fill: bright)[PART #number]
    v(6pt)
    text(40pt, weight: "bold", fill: white, title)
  }))
}

// Box with a colored edge and a name.
#let box-of(name, color, body) = block(
  width: 100%, breakable: true, fill: color.lighten(93%), stroke: (left: 3.5pt + color), inset: (left: 13pt, rest: 11pt), radius: (right: 4pt), above: 1.4em, below: 1.4em,
  { block(sticky: true, below: 0.8em, text(9.5pt, weight: "bold", fill: color, tracking: 0.08em, upper(name))); body })

// Words of each language that are bold and green.
#let words-of = (
  c: regex("\\b(?:void|unsigned|signed|char|int|float|double|bool|long|short|static|const|extern|struct|typedef|enum|if|else|for|while|do|switch|case|default|return|break|continue|sizeof)\\b|#\\w+"),
  python: regex("\\b(?:def|class|return|import|from|if|elif|else|for|while|in|with|as|None|True|False|and|or|not)\\b"),
  sh: regex("\\b(?:if|then|else|fi|for|do|done|set|cd|echo|exit)\\b"),
  make: regex("^[\\w.$()%-]+:"),
  glsl: regex("\\b(?:void|float|int|vec2|vec3|vec4|mat3|mat4|sampler2D|uniform|in|out|if|else|for|return)\\b|#\\w+"),
)

// One line of code: words of the language bold and green, comments gray.
#let code-line(line, lang, inside) = {
  if inside { return text(fill: gray, raw(line)) }
  let marks = if lang in ("python", "make", "sh") { ("#",) } else { ("//", "/*") }
  let cut = none
  for mark in marks {
    let at = line.position(mark)
    if at != none and (cut == none or at < cut) { cut = at }
  }
  let code = if cut == none { line } else { line.slice(0, cut) }
  let at = 0
  for found in code.matches(words-of.at(lang)) {
    raw(code.slice(at, found.start))
    text(weight: "bold", fill: green, raw(found.text))
    at = found.end
  }
  raw(code.slice(at))
  if cut != none { text(fill: gray, raw(line.slice(cut))) }
}

// Code with the numbers of its lines, cut into pieces at empty lines.
#let code(source, lang) = {
  let lines = source.split("\n")
  let inside = false
  let rows = ()
  let ends = ()
  for (i, line) in lines.enumerate() {
    let starts = lang in ("c", "glsl") and line.trim().starts-with("/*")
    if starts { inside = true }
    rows.push((align(right, text(font: mono, fill: rgb("#9fb0aa"), str(i + 1))), code-line(line, lang, inside)))
    if line.contains("*/") { inside = false }
    if line == "" or i == lines.len() - 1 { ends.push(i + 1) }
  }
  let start = 0
  for (number, end) in ends.enumerate() {
    let top = number == 0
    let bottom = number == ends.len() - 1
    block(width: 100%, breakable: end - start > 24, fill: pale, radius: (top: if top { 4pt } else { 0pt }, bottom: if bottom { 4pt } else { 0pt }),
      inset: (x: 5pt, top: if top { 8pt } else { 2.3pt }, bottom: if bottom { 8pt } else { 2.3pt }), above: if top { 1.2em } else { 0pt }, below: if bottom { 1.2em } else { 0pt }, {
        set text(size: 8.6pt)
        set par(leading: 0.6em, justify: false)
        show raw: set text(font: mono, size: 8.6pt)
        grid(columns: (21pt, 1fr), column-gutter: 7pt, row-gutter: 4.4pt, ..rows.slice(start, end).flatten())
      })
    start = end
  }
}

// What the terminal shows. Lines after a prompt are typed by the reader.
#let terminal(source) = {
  let lines = source.split("\n")
  block(width: 100%, breakable: lines.len() > 20, fill: night, radius: 4pt, inset: 11pt, above: 1.2em, below: 1.2em, {
    show raw: set text(font: mono, size: 8.6pt)
    set par(leading: 0.6em, spacing: 0.6em, justify: false)
    for line in lines {
      let prompt = line.match(regex("^(\\$|\\(lldb\\)) "))
      let shown = if prompt != none {
        text(fill: bright, raw(prompt.text))
        text(fill: white, raw(line.slice(prompt.end)))
      } else { text(fill: rgb("#b9cbc4"), raw(if line == "" { " " } else { line })) }
      block(shown)
    }
  })
}

// Lines that are no program: output, drawings and tables of dots.
#let plain(source) = {
  let lines = source.split("\n")
  let longest = calc.max(..lines.map(line => line.clusters().len()), 1)
  let size = calc.min(9pt, 455pt / (longest * 0.61))
  block(breakable: lines.len() > 30, width: 100%, fill: pale, radius: 4pt, inset: 11pt, above: 1.2em, below: 1.2em, {
    set par(leading: 0.5em, justify: false)
    show raw: set text(font: mono, size: size)
    raw(block: true, source)
  })
}

// A picture in the middle, with words below.
#let picture(path, words) = figure(block(inset: (y: 6pt), image(path, width: 92%)), caption: words, numbering: none, supplement: none, kind: "picture")
