# Torrey Hills community pages

One page every three days, starting 2026-12-23, for the 17 neighborhoods the Torrey Hills area
page names on its map. Each page is a community page like the others: a JSON in
`tools/communities/`, built by `tools/build_communities.py`, released on its `publish_on` date.

How a page gets made:

    python3 tools/make_neighborhood.py "<Name>"      # drafts tools/communities/<slug>.json
    # then check every drafted number against the sales data and fix the JSON by hand
    python3 tools/build_communities.py <slug>
    python3 tools/build_all.py                       # links it everywhere, runs check_urls.py

Two things to watch, both of which produced wrong numbers on the first page before they were
caught:

- **Match sales on `community_name`.** That is the field `build_area.py` and the page's own
  sales feed use. Filtering `sold_data.load_sales()` on `neighborhood` or `subdivision` instead
  silently drops most of a community's sales and all of its recent ones.
- **The draft is a starting point, not a source.** On Trilogy `make_neighborhood.py` produced a
  median lot of 44,416 sq ft, which is the shared parcel rather than anyone's yard, and
  "2-bedroom homes are the most common" when 43 of 56 sales were 3-bedroom. Check every figure
  before it goes on a page, and leave out what you cannot source.

## Order

Most-documented first, and early where Sez has his own photographs of the place. Sales are
closed single-family MLS sales by `community_name`; "12 mo" and "5 yr" count back from
2026-12-23.

| # | Date | Neighborhood | Sales all | 5 yr | 12 mo | Sq ft sold | Built | Sez's media |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-23 | Trilogy | 56 | 14 | 1 | 1,174–1,944 | 1996–1999 | 18 photos + 17 drone, 2026-10-18 |
| 2 | 2026-12-26 | Sands | 26 | 12 | 4 | 1,954–2,806 | 1998–2000 | 5 photos |
| 3 | 2026-12-29 | Torrey View | 30 | 11 | 2 | 2,145–3,152 | 1997–1999 | none (see the Built log) |
| 4 | 2027-01-01 | Torrey Woods Estates | 24 | 8 | 2 | 3,810–4,579 | 2001–2003 | — |
| 5 | 2027-01-04 | Sansonnet | 28 | 7 | 2 | 2,468–3,893 | 2000–2001 | — |
| 6 | 2027-01-07 | Shores | 24 | 7 | 0 | 2,480–3,504 | 1998–2000 | — |
| 7 | 2027-01-10 | Greenbriar | 20 | 7 | 1 | 1,809–2,274 | 2001–2003 | — |
| 8 | 2027-01-13 | St. Augustine | 20 | 5 | 1 | 1,818–2,872 | 2000–2001 | — |
| 9 | 2027-01-16 | Searidge | 12 | 5 | 0 | 2,514–3,090 | 2001 | — |
| 10 | 2027-01-19 | Coves | 18 | 3 | 1 | 2,222–2,605 | 1999–2000 | 7 photos, filed as "The Cove" |
| 11 | 2027-01-22 | Montecito | 16 | 4 | 1 | 2,679–3,627 | 2000–2001 | — |
| 12 | 2027-01-25 | Monte Claire | 12 | 4 | 2 | 3,246–3,864 | 2000–2001 | — |
| 13 | 2027-01-28 | Gables | 11 | 4 | 2 | 3,159–3,701 | 2001–2003 | — |
| 14 | 2027-01-31 | Torrey Point | 11 | 4 | 1 | 2,796–3,292 | 1999–2000 | 4 drone photos |
| 15 | 2027-02-03 | La Strada | 12 | 3 | 1 | 3,093–3,924 | 2001–2004 | — |
| 16 | 2027-02-06 | Sea Country | 14 | 2 | 0 | 3,090–4,260 | 1999–2001 | — |
| 17 | 2027-02-09 | Vantage Point | 5 | 3 | 1 | 2,926–3,737 | 2001–2003 | — |

The last page lands 48 days after the first.

Three neighborhoods have no sale in the last year: Shores, Searidge and Sea Country. Those
pages must not carry a "last 12 months" price. The builder's default price section groups the
most recent sales by home size over two years, five where a size has fewer than two recent
sales, and stamps the date it was built; that is the honest section for them, with the price
history below it.

## Built log

| Date | Neighborhood | URL | Notes |
|---|---|---|---|
| 2026-12-23 | Trilogy | /trilogy-carmel-valley/ | 189 homes, gated, 1996–1999, pool and spa. Three phases and their address ranges taken from the directory board inside the gate in Sez's own photograph. Builder name left off: only other agents' sites give one. |
| 2026-12-26 | Sands | /sands-torrey-hills/ | Built 2026-12-28, two days late. 107 homes, not gated, 1998–2000, on Calle Isabelino, Calle Mar de Ballenas and Corte Isabelino. HOA $26–$28 a month and Mello-Roos about $1,744–$2,191 a year, from the ten sales since April 2024. Three two-story floor plans from the Cal Title sheets via content-brain, flagged as estimates: homes have sold at 2,806 sq ft, above the largest plan. The "The Sands" monument and the open, ungated entrance come from Sez's own photographs (GPS inside the boundary, 2026-10-18). What the HOA dues cover is not recorded anywhere, so the page does not say. |
| 2026-12-30 | Torrey View | /torrey-view-torrey-hills/ | Built 2026-12-30, one day late. 121 homes, 1997&ndash;1999, the westernmost community in Torrey Hills &mdash; every other one sits east of it. All 30 recorded MLS sales are on Torrey View Court, numbers 3596 to 3791; two sold in the last 12 months ($2.44M and $2.6M), four in two years (median $2.33M, about $869/sq ft against $863 for Carmel Valley). HOA $210&ndash;$245 a month from the seven sales since February 2024; what it covers is not recorded, so the page does not say. Mello-Roos set to "Some homes": four of those seven reported about $855 a year and three reported none. Four floor plans from the content-brain record, flagged as estimates; homes have sold at 3,152 sq ft, well above the largest plan. **No photo:** the three drone frames filed under Torrey View were shot about 40 m east of the boundary at gimbal headings 0&deg;, 50&deg; and 135&deg;, while the community lies at 276&deg; &mdash; they face San Raphael, Monte Claire and Torrey Point, not Torrey View. No photograph of Sez's, anywhere in the library, has GPS inside the boundary, so the page ships without one. The sold-listings feed was returning HTTP 500 on every page but its first all morning, so the build ran off the shared cache (complete, and identical to the live feed where the two overlap); both builders now fall back to it instead of silently dropping price sections. |

## One thing to settle

Sez's photographs of this area include two of a **San Raphael** entrance. San Raphael is not one
of the 17: the area map has no boundary for it, so it never reaches the hub, and no sale is
recorded under that community name. Worth asking him whether it is a Torrey Hills neighborhood
in its own right, part of one of the 17, or outside the area. If it needs its own page the run
goes to 2027-02-12.

## The URL pattern

The SEO plan gives every Torrey Hills community a `<name>-torrey-hills` URL (`/sands-torrey-hills/`,
`/torrey-view-torrey-hills/`, and so on), and `-carmel-valley` only for communities outside the area.
`make_neighborhood.py` used to hard-code `-carmel-valley` for everything, which is how page 1 shipped at
`/trilogy-carmel-valley/` instead of the planned `/trilogy-torrey-hills/`. The script now follows the plan,
so pages 2 to 17 draft at the right address. Trilogy was left where it is; moving it needs a redirect and
is Sez's call.
