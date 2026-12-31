// The whole book: cover, the game in pictures, contents, weeks and the back.
#import "style.typ": *

// A line of the contents, with the number of the week and the title of its part.
#let line(entry) = {
  let title = entry.element.body
  let found = query(<week>).filter(it => it.value.title == title)
  let number = if found.len() == 0 { 0 } else { found.first().value.number }
  let part = parts.position(it => it.at(1) == number)
  if part != none {
    block(above: 1.3em, below: 0.6em, sticky: true, strong(text(fill: green)[Part #(part + 1): #parts.at(part).at(0)]))
  }
  let label = if number == 0 { "" } else { str(number) }
  if title == [Glossary] { v(0.8em) }
  link(entry.element.location(), block(above: 0.62em, below: 0.62em, box(width: 2em, label) + entry.inner()))
}

#show: book
#include "cover.typ"
#counter(page).update(1)
#include "showcase.typ"
#include "build/front.typ"
#{
  show outline.entry.where(level: 1): line
  outline(title: [Contents], depth: 1, target: heading.where(level: 1))
}
#include "build/weeks.typ"
#include "build/back.typ"
