// Step 2 - Area with a winter-cereal profile in four zones (80 km circles, not wilaya limits)
var centres = {Ouargla: [5.33, 31.95], El_Meniaa: [2.88, 30.58], Timimoun: [0.23, 29.26], Adrar: [-0.29, 27.87]};
var years = [2019, 2020, 2021, 2022, 2023, 2024, 2025];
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
var rows = [];
Object.keys(centres).forEach(function (name) {
  var geom = ee.Geometry.Point(centres[name]).buffer(80000);
  years.forEach(function (y) {
    var ha = ee.Image.pixelArea().divide(1e4).updateMask(cereal(y, geom)).rename('ha')
      .reduceRegion({reducer: ee.Reducer.sum(), geometry: geom, scale: 60, maxPixels: 1e10, tileScale: 4}).get('ha');
    rows.push(ee.Feature(null, {zone: name, season: y + '/' + (y + 1), ha: ha}));
  });
});
Export.table.toDrive({collection: ee.FeatureCollection(rows), description: 'zone_comparison',
  fileFormat: 'CSV', selectors: ['zone', 'season', 'ha']});
