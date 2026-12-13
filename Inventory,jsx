import React, { useEffect, useMemo, useState } from "react";
import { ShieldCheck, Phone, Search, Gauge, ArrowRight, Home } from "lucide-react";

const money = (n) => (n == null ? "Call for price" : "$" + n.toLocaleString("en-CA"));

export default function Inventory() {
  const [vehicles, setVehicles] = useState(null);
  const [updated, setUpdated] = useState("");
  const [q, setQ] = useState("");
  const [sort, setSort] = useState("new");

  useEffect(() => {
    fetch("/inventory.json", { cache: "no-cache" })
      .then((r) => r.json())
      .then((d) => { setVehicles(d.vehicles || []); setUpdated(d.updated || ""); })
      .catch(() => setVehicles([]));
  }, []);

  const list = useMemo(() => {
    const price = (v) => v.finance_price ?? v.cash_price ?? Infinity;
    const term = q.trim().toLowerCase();
    const out = (vehicles || []).filter((v) =>
      !term || `${v.title} ${v.slug} ${v.year}`.toLowerCase().includes(term));
    const sorters = {
      new: (a, b) => b.year - a.year,
      plow: (a, b) => price(a) - price(b),
      phigh: (a, b) => (price(b) === Infinity ? -1 : price(b)) - (price(a) === Infinity ? -1 : price(a)),
      kmlow: (a, b) => (a.km ?? 1e9) - (b.km ?? 1e9),
    };
    return out.sort(sorters[sort]);
  }, [vehicles, q, sort]);

  const apply = (v) => {
    window.location.hash = "apply=" + encodeURIComponent(`${v.title}${v.stock ? " (Stock #" + v.stock + ")" : ""}`);
  };

  return (
    <div className="page">
      <div className="background">
        <div className="orb orb1" /><div className="orb orb2" /><div className="grid-bg" />
      </div>

      <nav className="nav">
        <div className="brand-wrap">
          <div className="logo"><ShieldCheck size={22} /></div>
          <div><p className="brand">I AM Approved</p><p className="tagline">Easy Auto Finance</p></div>
        </div>
        <div className="nav-actions">
          <a href="#" className="nav-link"><Home size={15} /> Apply</a>
          <a href="tel:+14372240801" className="call-link"><Phone size={16} /> Call now</a>
        </div>
      </nav>

      <main className="inv-main">
        <h1 className="inv-title">Available Vehicles</h1>
        <p className="inv-sub">Pick a vehicle, then get approved. No obligation.</p>

        <div className="inv-bar">
          <label className="inv-search"><Search size={18} />
            <input type="search" placeholder="Search make, model, year…" value={q} onChange={(e) => setQ(e.target.value)} />
          </label>
          <select value={sort} onChange={(e) => setSort(e.target.value)}>
            <option value="new">Newest year</option>
            <option value="plow">Price: low to high</option>
            <option value="phigh">Price: high to low</option>
            <option value="kmlow">Lowest kilometres</option>
          </select>
        </div>

        <p className="inv-count">
          {vehicles === null ? "Loading…" : `${list.length} vehicle${list.length === 1 ? "" : "s"}`}
          {updated && vehicles?.length ? ` · updated ${new Date(updated).toLocaleDateString("en-CA")}` : ""}
        </p>

        {vehicles && vehicles.length === 0 && (
          <div className="inv-empty">Inventory is updating. Please check back soon or call <a href="tel:+14372240801">437-224-0801</a>.</div>
        )}

        <div className="inv-grid">
          {list.map((v) => (
            <article className="inv-card" key={v.id}>
              <div className="inv-photo" style={v.image ? { backgroundImage: `url("${v.image}")` } : undefined} />
              <div className="inv-body">
                {v.certified && <span className="inv-badge">Certified</span>}
                <h3>{v.title}</h3>
                <p className="inv-meta"><Gauge size={14} /> {v.km != null ? v.km.toLocaleString("en-CA") + " km" : "—"}{v.stock ? ` · Stock #${v.stock}` : ""}</p>
                <p className="inv-price">{money(v.finance_price ?? v.cash_price)} <small>+ tax &amp; licensing</small></p>
                <button type="button" className="btn primary" onClick={() => apply(v)}>Get approved for this vehicle <ArrowRight size={18} /></button>
              </div>
            </article>
          ))}
        </div>
      </main>

      <footer className="footer">
        <p>© 2026 IAM APPROVED. All Rights Reserved.</p>
        <p>Prices and availability subject to change. Financing options subject to lender approval.</p>
      </footer>
    </div>
  );
}
