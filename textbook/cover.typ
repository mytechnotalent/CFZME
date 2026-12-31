// The cover.
#import "style.typ": *

// A word of the title with a red and a blue shadow.
#let shout(body, color) = {
  set text(70pt, weight: "bold", font: mono)
  box({
    place(dx: -3pt, text(fill: rgb("#ff3d5e"), body))
    place(dx: 3pt, text(fill: rgb("#3da5ff"), body))
    text(fill: color, body)
  })
}

#page(margin: 0pt, fill: night, header: none, footer: none, {
  set align(center)
  v(30pt)
  shout([C FROM], rgb("#ffcf33"))
  v(-50pt)
  shout([ZERO], white)
  v(-26pt)
  text(14pt, font: mono, fill: bright)[> build your own first-person game in C\_]
  v(14pt)
  image("logo.svg", width: 138pt)
  v(16pt)
  stack(spacing: 3pt, ..("#c2123a", "#e8701a", "#e8c01a", "#2fbf4f", "#1a9fe8", "#7a3fe0").map(c => rect(width: 100%, height: 5pt, fill: rgb(c))))
  v(-8pt)
  image("build/play-drones.jpg", width: 100%, height: 236pt, fit: "cover")
  v(1fr)
  text(12pt, fill: soft)[MAC EDITION]
  v(-4pt)
  text(20pt, weight: "bold", font: mono, fill: white)[KEVIN THOMAS]
  v(20pt)
})
