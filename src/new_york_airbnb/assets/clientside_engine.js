/* Client-side filtering & 6 Tufte chart updaters for zero-backend GitHub Pages execution */
window.dash_clientside = window.dash_clientside || {};

(function () {
  let cachedPromise = null;

  async function loadData() {
    if (!cachedPromise) {
      cachedPromise = fetch("assets/data/listings.json").then((res) => {
        if (!res.ok) throw new Error("Falha ao carregar listings.json");
        return res.json();
      });
    }
    return cachedPromise;
  }

  function percentile(sortedArr, p) {
    if (!sortedArr.length) return 0;
    const idx = (sortedArr.length - 1) * p;
    const lo = Math.floor(idx);
    const hi = Math.ceil(idx);
    if (lo === hi) return sortedArr[lo];
    return sortedArr[lo] + (sortedArr[hi] - sortedArr[lo]) * (idx - lo);
  }

  window.dash_clientside.nyAirbnb = {
    updateDashboard: async function (
      boroughs,
      roomTypes,
      priceRange,
      stayRegime,
      ratingRange,
      currentMapFig,
      currentPriceFig,
      currentBoroughFig,
      currentRoomBoroughFig,
      currentLL18ShareFig,
      currentAvailFig,
      currentTopHoodsFig
    ) {
      const payload = await loadData();
      const cols = payload.columns;
      const n = cols.id.length;

      const hasBorough = Array.isArray(boroughs) && boroughs.length > 0;
      const hasRoom = Array.isArray(roomTypes) && roomTypes.length > 0;
      const bSet = hasBorough ? new Set(boroughs) : null;
      const rSet = hasRoom ? new Set(roomTypes) : null;
      const minP = priceRange ? priceRange[0] : 0;
      const maxP = priceRange ? priceRange[1] : 999;
      const minR = ratingRange ? ratingRange[0] : 0;
      const maxR = ratingRange ? ratingRange[1] : 5;
      const filterByRating = minR > 0 || maxR < 5;

      const indices = [];
      const filteredPrices = [];
      let longTermCount = 0;
      let ratingSum = 0;
      let ratingCount = 0;

      for (let i = 0; i < n; i++) {
        if (bSet && !bSet.has(cols.neighbourhood_group[i])) continue;
        if (rSet && !rSet.has(cols.room_type[i])) continue;

        const p = cols.price[i];
        if (p > 999 || p < minP || p > maxP) continue;

        const mn = cols.minimum_nights[i];
        if (stayRegime === "short" && mn >= 30) continue;
        if (stayRegime === "long" && mn < 30) continue;

        const rt = cols.rating[i];
        if (filterByRating && (rt === null || rt < minR || rt > maxR)) continue;

        indices.push(i);
        filteredPrices.push(p);
        if (mn >= 30) longTermCount++;
        if (rt !== null) {
          ratingSum += rt;
          ratingCount++;
        }
      }

      const count = indices.length;
      const sortedP = filteredPrices.slice().sort((a, b) => a - b);
      const med = percentile(sortedP, 0.5);
      const q1 = percentile(sortedP, 0.25);
      const q3 = percentile(sortedP, 0.75);
      const pctLL18 = count > 0 ? (longTermCount / count) * 100 : 0;
      const avgRating = ratingCount > 0 ? ratingSum / ratingCount : 0;

      const kpiCount = count.toLocaleString("pt-BR");
      const kpiMedian = `$${Math.round(med)}`;
      const kpiLL18 = `${pctLL18.toFixed(1).replace(".", ",")}%`;
      const kpiRating = `★ ${avgRating.toFixed(2).replace(".", ",")}`;

      // Map update (downsample to 5000 if huge for fast WebGL frame)
      const step = count > 5000 ? Math.ceil(count / 5000) : 1;
      const mLat = [], mLon = [], mColor = [], mSize = [], mText = [], mCustom = [];
      for (let k = 0; k < count; k += step) {
        const idx = indices[k];
        const revs = cols.number_of_reviews[idx] || 0;
        const rt = cols.rating[idx];
        const rtStr = rt !== null ? `★ ${rt.toFixed(2)}` : "Sem avaliação";
        mLat.push(cols.latitude[idx]);
        mLon.push(cols.longitude[idx]);
        mColor.push(Math.min(cols.price[idx], 999));
        mSize.push(Number((6 + Math.min(Math.sqrt(Math.max(0, revs)), 14)).toFixed(1)));
        mText.push(cols.name[idx]);
        mCustom.push([
          cols.neighbourhood_group[idx],
          cols.neighbourhood[idx],
          cols.room_type[idx],
          cols.price[idx],
          cols.minimum_nights[idx],
          revs,
          cols.availability_365[idx],
          rtStr,
        ]);
      }

      const nextMap = JSON.parse(JSON.stringify(currentMapFig));
      nextMap.data[0].lat = mLat;
      nextMap.data[0].lon = mLon;
      nextMap.data[0].marker.color = mColor;
      nextMap.data[0].marker.size = mSize;
      nextMap.data[0].text = mText;
      nextMap.data[0].customdata = mCustom;

      // 1. Price Distribution (linear scale only)
      const nextPriceFig = JSON.parse(JSON.stringify(currentPriceFig));
      nextPriceFig.data[0].x = filteredPrices;
      nextPriceFig.data[1].x = filteredPrices;
      nextPriceFig.layout.xaxis2.type = "linear";
      nextPriceFig.layout.xaxis2.title = { text: "Diária em USD" };
      if (nextPriceFig.layout.shapes && nextPriceFig.layout.shapes[0]) {
        nextPriceFig.layout.shapes[0].x0 = med;
        nextPriceFig.layout.shapes[0].x1 = med;
      }
      if (nextPriceFig.layout.annotations && nextPriceFig.layout.annotations[0]) {
        nextPriceFig.layout.annotations[0].x = med;
        nextPriceFig.layout.annotations[0].text = `Mediana: $${Math.round(med)} (IQR: $${Math.round(q1)}–$${Math.round(q3)})`;
      }

      // Groupings by Borough & Neighbourhood
      const byBorough = {};
      const byBoroughRoom = {};
      const byBoroughLL18 = {};
      const shortAvail = [];
      const longAvail = [];
      const byHood = {};

      for (let k = 0; k < count; k++) {
        const idx = indices[k];
        const b = cols.neighbourhood_group[idx];
        const p = cols.price[idx];
        const rt = cols.room_type[idx];
        const mn = cols.minimum_nights[idx];
        const av = cols.availability_365[idx];
        const hood = cols.neighbourhood[idx];

        if (!byBorough[b]) byBorough[b] = [];
        byBorough[b].push(p);

        if (!byBoroughRoom[b]) byBoroughRoom[b] = { entire: [], priv: [] };
        if (rt === "Entire home/apt") byBoroughRoom[b].entire.push(p);
        else if (rt === "Private room") byBoroughRoom[b].priv.push(p);

        if (!byBoroughLL18[b]) byBoroughLL18[b] = { total: 0, long: 0 };
        byBoroughLL18[b].total++;
        if (mn >= 30) byBoroughLL18[b].long++;

        if (mn >= 30) longAvail.push(av);
        else shortAvail.push(av);

        if (!byHood[hood]) byHood[hood] = [];
        byHood[hood].push(p);
      }

      // 2. Borough Cleveland Dot Plot
      const bStats = Object.keys(byBorough).map((b) => {
        const arr = byBorough[b].sort((a, b2) => a - b2);
        return {
          b,
          q1: percentile(arr, 0.25),
          med: percentile(arr, 0.5),
          q3: percentile(arr, 0.75),
        };
      });
      bStats.sort((a, b) => a.med - b.med);

      const nextBoroughFig = JSON.parse(JSON.stringify(currentBoroughFig));
      const newBoroughData = [];
      for (const item of bStats) {
        newBoroughData.push({
          type: "scatter",
          x: [item.q1, item.q3],
          y: [item.b, item.b],
          mode: "lines",
          line: { color: "#B0B0B0", width: 3 },
          hoverinfo: "skip",
        });
      }
      newBoroughData.push({
        type: "scatter",
        x: bStats.map((d) => d.med),
        y: bStats.map((d) => d.b),
        mode: "markers+text",
        marker: { color: "#FF385C", size: 11 },
        text: bStats.map((d) => `$${Math.round(d.med)}`),
        textposition: "top center",
        textfont: { size: 11, color: "#222222" },
        hovertemplate: "<b>%{y}</b><br>Mediana: $%{x:.0f}<extra></extra>",
      });
      nextBoroughFig.data = newBoroughData;

      // 3. Dumbbell Room Type by Borough
      const orderedBoroughs = bStats.map((d) => d.b);
      const entireMeds = [];
      const privMeds = [];
      const nextRoomBoroughFig = JSON.parse(JSON.stringify(currentRoomBoroughFig));
      const rbData = [];
      for (const b of orderedBoroughs) {
        const eArr = byBoroughRoom[b].entire.sort((a, c) => a - c);
        const pArr = byBoroughRoom[b].priv.sort((a, c) => a - c);
        const eVal = eArr.length ? percentile(eArr, 0.5) : null;
        const pVal = pArr.length ? percentile(pArr, 0.5) : null;
        entireMeds.push(eVal);
        privMeds.push(pVal);
        if (eVal !== null && pVal !== null) {
          rbData.push({
            type: "scatter",
            x: [pVal, eVal],
            y: [b, b],
            mode: "lines",
            line: { color: "#CCCCCC", width: 2.5 },
            hoverinfo: "skip",
            showlegend: false,
          });
        }
      }
      rbData.push({
        type: "scatter",
        x: privMeds,
        y: orderedBoroughs,
        mode: "markers+text",
        name: "Quarto privativo",
        marker: { color: "#00204C", size: 10 },
        text: privMeds.map((v) => (v !== null ? `$${Math.round(v)} ` : "")),
        textposition: "middle left",
        textfont: { size: 10, color: "#00204C" },
      });
      rbData.push({
        type: "scatter",
        x: entireMeds,
        y: orderedBoroughs,
        mode: "markers+text",
        name: "Imóvel inteiro",
        marker: { color: "#FF385C", size: 10 },
        text: entireMeds.map((v) => (v !== null ? ` $${Math.round(v)}` : "")),
        textposition: "middle right",
        textfont: { size: 10, color: "#FF385C" },
      });
      nextRoomBoroughFig.data = rbData;

      // 4. LL18 Regime Share Stacked Bars
      const nextLL18ShareFig = JSON.parse(JSON.stringify(currentLL18ShareFig));
      const longPcts = orderedBoroughs.map((b) => {
        const st = byBoroughLL18[b];
        return st && st.total ? Number(((st.long / st.total) * 100).toFixed(1)) : 0;
      });
      const shortPcts = longPcts.map((v) => Number((100 - v).toFixed(1)));
      nextLL18ShareFig.data[0].y = orderedBoroughs;
      nextLL18ShareFig.data[0].x = longPcts;
      nextLL18ShareFig.data[0].text = longPcts.map((v) => `${v.toFixed(1)}%`);
      nextLL18ShareFig.data[1].y = orderedBoroughs;
      nextLL18ShareFig.data[1].x = shortPcts;
      nextLL18ShareFig.data[1].text = shortPcts.map((v) => `${v.toFixed(1)}%`);

      // 5. Availability Bimodal Boxplot + Unified Summary Marker
      const nextAvailFig = JSON.parse(JSON.stringify(currentAvailFig));
      nextAvailFig.data[0].x = shortAvail;
      nextAvailFig.data[1].x = longAvail;
      if (nextAvailFig.data[2]) {
        const sSorted = shortAvail.slice().sort((a, b) => a - b);
        const lSorted = longAvail.slice().sort((a, b) => a - b);
        const sQ1 = percentile(sSorted, 0.25);
        const sMed = percentile(sSorted, 0.5);
        const sQ3 = percentile(sSorted, 0.75);
        const sMean = sSorted.length ? sSorted.reduce((a, b) => a + b, 0) / sSorted.length : 0;
        const lQ1 = percentile(lSorted, 0.25);
        const lMed = percentile(lSorted, 0.5);
        const lQ3 = percentile(lSorted, 0.75);
        const lMean = lSorted.length ? lSorted.reduce((a, b) => a + b, 0) / lSorted.length : 0;
        nextAvailFig.data[2].x = [sMed, lMed];
        nextAvailFig.data[2].customdata = [
          [sQ1, sQ3, sMean],
          [lQ1, lQ3, lMean],
        ];
        if (nextAvailFig.layout.annotations && nextAvailFig.layout.annotations.length >= 2) {
          nextAvailFig.layout.annotations[0].x = sMed;
          nextAvailFig.layout.annotations[0].text = `Mediana: ${Math.round(sMed)}d`;
          nextAvailFig.layout.annotations[1].x = lMed;
          nextAvailFig.layout.annotations[1].text = `Mediana: ${Math.round(lMed)}d`;
        }
      }

      // 6. Top 12 Neighbourhoods Lollipop
      const hoodStats = Object.keys(byHood)
        .map((h) => {
          const arr = byHood[h].sort((a, b) => a - b);
          return { h, count: arr.length, med: percentile(arr, 0.5) };
        })
        .sort((a, b) => b.count - a.count)
        .slice(0, 12)
        .sort((a, b) => a.count - b.count);

      const nextTopHoodsFig = JSON.parse(JSON.stringify(currentTopHoodsFig));
      const hoodData = [];
      for (const item of hoodStats) {
        hoodData.push({
          type: "scatter",
          x: [0, item.count],
          y: [item.h, item.h],
          mode: "lines",
          line: { color: "#D0D0D0", width: 2 },
          hoverinfo: "skip",
        });
      }
      hoodData.push({
        type: "scatter",
        x: hoodStats.map((d) => d.count),
        y: hoodStats.map((d) => d.h),
        mode: "markers+text",
        marker: {
          size: 10,
          color: hoodStats.map((d) => d.med),
          colorscale: "Cividis",
          showscale: true,
          colorbar: { title: { text: "Mediana $", font: { size: 10 } }, thickness: 10 },
        },
        text: hoodStats.map((d) => ` ${d.count} ($${Math.round(d.med)})`),
        textposition: "middle right",
        textfont: { size: 10, color: "#222222" },
        hovertemplate: "<b>%{y}</b><br>Anúncios: %{x}<extra></extra>",
      });
      nextTopHoodsFig.data = hoodData;
      const maxHoodCount = hoodStats.length ? Math.max(...hoodStats.map((d) => d.count)) : 100;
      nextTopHoodsFig.layout.xaxis.range = [0, maxHoodCount * 1.28];

      return [
        kpiCount,
        kpiMedian,
        kpiLL18,
        kpiRating,
        nextMap,
        nextPriceFig,
        nextBoroughFig,
        nextRoomBoroughFig,
        nextLL18ShareFig,
        nextAvailFig,
        nextTopHoodsFig,
      ];
    },
  };
})();
