// Step 1 - Sentinel-1 / Sentinel-2 availability audit (first run on Ouargla).
// Draw a rectangle around candidate pivots and name it "zone" before running.
var debut = ee.Date('2019-09-01');
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(zone)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20));
var s1 = ee.ImageCollection('COPERNICUS/S1_GRD').filterBounds(zone)
  .filter(ee.Filter.eq('instrumentMode', 'IW'))
  .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VH'));
function nbDates(col, d0, d1) {
  return col.filterDate(d0, d1).aggregate_array('system:time_start')
    .map(function (t) { return ee.Date(t).format('YYYY-MM-dd'); }).distinct().size();
}
var table = ee.FeatureCollection(ee.List.sequence(0, 87).map(function (i) {
  var d0 = debut.advance(i, 'month'), d1 = d0.advance(1, 'month');
  return ee.Feature(null, {month: d0.format('YYYY-MM'),
    S2_dates: nbDates(s2, d0, d1), S1_dates: nbDates(s1, d0, d1)});
}));
Export.table.toDrive({collection: table, description: 'image_availability_audit', fileFormat: 'CSV',
  selectors: ['month', 'S2_dates', 'S1_dates']});
Map.centerObject(zone, 11);
Map.addLayer(zone, {color: 'red'}, 'zone');
