// The game at the beginning of the book, with screenshots of the real program.
#import "style.typ": *

// One page: number, name, weeks, words and its four pictures.
#let game(number, name, about, ..pictures) = page(margin: (x: 26pt, y: 40pt), fill: night, header: none, footer: none, {
  set text(fill: white)
  text(12pt, font: mono, fill: bright)[THE GAME YOU WILL BUILD #h(1fr) #number OF 3]
  v(2pt)
  text(32pt, weight: "bold", name)
  v(-12pt)
  text(13pt, fill: soft, about)
  v(16pt)
  grid(columns: (1fr, 1fr), column-gutter: 14pt, row-gutter: 26pt, ..pictures.pos().map(((file, words)) => {
    image("build/" + file + ".jpg", width: 100%)
    v(-4pt)
    align(center, text(11pt, fill: soft, words))
  }))
  v(1fr)
  align(center, text(10.5pt, fill: rgb("#8fa39b"))[Real screenshots of the game in this book.])
})

#game(1, "Four Rooms", [Walk through four lit rooms, open the blast doors and find the gear pieces. You build it in weeks 10 to 22.],
  ("play-spawn", [Where you start]), ("play-door-opening", [A door slides open]), ("play-door-open", [Into the next room]), ("play-piece", [A gear piece]))
#game(2, "Hunter Drones", [Drones fly at you. You have a shotgun. You build it in weeks 23 to 29.],
  ("play-drones", [They come for you]), ("play-shoot", [Fire]), ("play-explosion", [A drone bursts]), ("play-hurt", [Your health runs low]))
#game(3, "The Way Out", [Collect every piece, then reach the exit. You finish it in weeks 22, 30 and 31.],
  ("play-exit-locked", [The exit is locked]), ("play-exit-open", [All pieces: it opens]), ("play-win", [You win]), ("play-spawn", [Start again]))
