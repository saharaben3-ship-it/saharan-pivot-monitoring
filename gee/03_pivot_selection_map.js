// Step 3 - Map used to hand-pick pivots around El Meniaa (seasons 2019/20 to 2023/24 only)
var g = ee.Geometry.Point([2.88, 30.58]).buffer(150000);
function ndvi(img) {
  var scl = img.select('SCL');
  var ok = scl.neq(3).and(scl.neq(8)).and(scl.neq(9)).and(scl.neq(10));
  return img.updateMask(ok).normalizedDifference(['B8', 'B4']).rename('NDVI');
}
// Probable winter cereal: low in autumn, peak in winter-spring, bare in June
function cereal(year, geom) {
  var col = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(geom)
    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 40));
  function period(a, b) { return col.filterDate(a, b).map(ndvi); }
  var before = period(year + '-10-01', year + '-11-16').median();
  var peak = period((year + 1) + '-01-01', (year + 1) + '-04-16').max();
  var after = period((year + 1) + '-06-01', (year + 1) + '-07-01').median();
  return before.lt(0.3).and(peak.gt(0.5)).and(after.lt(0.25)).rename('cereal');
}
var frequency = ee.ImageCollection([2019, 2020, 2021, 2022, 2023].map(function (y) { return cereal(y, g); }))
  .sum().clip(g);
Map.setOptions('SATELLITE');
Map.centerObject(g, 10);
Map.addLayer(frequency.updateMask(frequency.gte(2)),
  {min: 2, max: 5, palette: ['ff00ff', 'ffff00', '00ffff', '0000ff']}, 'cereal seasons (2 to 5)');
