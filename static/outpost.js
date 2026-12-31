// Each path uses station tiles as SVG units, with bends at tile centres.
const figure = document.querySelector('#outpost-routes')
const slider = figure.querySelector('input')
const walks = Array.from(figure.querySelectorAll('svg'), plan => {
  const path = plan.querySelector('path')
  const trail = path.cloneNode()
  trail.classList.add('trail')
  path.before(trail)
  return {
    path,
    length: Math.round(path.getTotalLength()),
    marker: plan.querySelector('circle').cloneNode(),
    caption: plan.previousElementSibling.querySelector('span')
  }
})

for (const walk of walks) {
  walk.marker.classList.add('officer')
  walk.path.parentNode.append(walk.marker)
}

function trace() {
  const step = Number(slider.value)
  figure.querySelector('output').value = step
  for (const {path, length, marker, caption} of walks) {
    const point = path.getPointAtLength(Math.min(step, length))
    path.style.strokeDasharray = step + ' 106'
    marker.setAttribute('cx', point.x)
    marker.setAttribute('cy', point.y)
    const left = length - step
    caption.textContent = left > 0 ? left + (left === 1 ? ' step left' : ' steps left') : 'Arrived in ' + length
  }
}

slider.addEventListener('input', trace)
for (const button of figure.querySelectorAll('button')) {
  button.addEventListener('click', () => {
    slider.value = button.value
    trace()
  })
}
trace()
figure.querySelector('section').hidden = false

// The clip paths group the room bounds from the station 184 survey by build era.
const eras = document.querySelector('#outpost-eras')
const [previous, next] = eras.querySelectorAll('button')
const sites = eras.querySelectorAll('path')
const captions = eras.querySelectorAll('figcaption span')
let current = 0

function reveal(index) {
  current = index
  previous.disabled = current === 0
  next.disabled = current === sites.length - 1
  eras.querySelector('output').value = 'Phase ' + (index + 1) + ' of ' + sites.length
  sites.forEach((site, i) => {
    site.style.display = i > index ? 'none' : ''
    captions[i].hidden = i !== index
  })
}

previous.addEventListener('click', () => reveal(current - 1))
next.addEventListener('click', () => reveal(current + 1))
reveal(0)
eras.hidden = false
