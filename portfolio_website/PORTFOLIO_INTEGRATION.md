# Add the drone project to your GitHub Pages portfolio

Your portfolio repository is the Solid State template. It already contains `index.html`, `generic.html`, `elements.html`, `assets/`, and `images/`.

## Files to copy

Copy these into the root of `waging-warr1or.github.io`:

- `drone-production-line.html` → root of the website repo
- `images/drone-production-cover.svg` → website repo `images/` folder

## Add a card to `index.html`

Search in `index.html` for the project/articles section. Add this card near your other projects:

```html
<article>
  <a href="drone-production-line.html" class="image"><img src="images/drone-production-cover.svg" alt="Drone production line" /></a>
  <h3 class="major">Drone Production Line</h3>
  <p>Python HMI and backend simulation for a drone manufacturing line with InfluxDB, Grafana, and CMMS maintenance tracking.</p>
  <a href="drone-production-line.html" class="special">View project</a>
</article>
```

## Update repository link

Inside `drone-production-line.html`, replace this placeholder if your actual project repo uses a different name:

```html
https://github.com/waging-warr1or/drone-production-line
```

## Git commands

```bash
git add drone-production-line.html images/drone-production-cover.svg index.html
git commit -m "Add drone production line portfolio page"
git push
```
