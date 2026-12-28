// Step 4 - NDVI and NDRE time series per pivot
// The 79 hand-picked pivot centres (ids match the data files)
var pivots = ee.FeatureCollection([
  ee.Feature(ee.Geometry.Point([2.776359, 30.448426]), {pivot: 0}),
  ee.Feature(ee.Geometry.Point([2.769149, 30.444282]), {pivot: 1}),
  ee.Feature(ee.Geometry.Point([2.762969, 30.438658]), {pivot: 2}),
  ee.Feature(ee.Geometry.Point([2.755416, 30.438066]), {pivot: 3}),
  ee.Feature(ee.Geometry.Point([3.007072, 30.378847]), {pivot: 4}),
  ee.Feature(ee.Geometry.Point([2.940811, 30.374997]), {pivot: 5}),
  ee.Feature(ee.Geometry.Point([2.95111, 30.382994]), {pivot: 6}),
  ee.Feature(ee.Geometry.Point([2.934974, 30.403427]), {pivot: 7}),
  ee.Feature(ee.Geometry.Point([2.926734, 30.360482]), {pivot: 8}),
  ee.Feature(ee.Geometry.Point([3.062004, 30.45908]), {pivot: 9}),
  ee.Feature(ee.Geometry.Point([3.194183, 30.435106]), {pivot: 10}),
  ee.Feature(ee.Geometry.Point([3.167747, 30.432738]), {pivot: 11}),
  ee.Feature(ee.Geometry.Point([3.026298, 30.532457]), {pivot: 12}),
  ee.Feature(ee.Geometry.Point([3.086723, 30.567641]), {pivot: 13}),
  ee.Feature(ee.Geometry.Point([3.021491, 30.575031]), {pivot: 14}),
  ee.Feature(ee.Geometry.Point([2.829231, 30.710021]), {pivot: 15}),
  ee.Feature(ee.Geometry.Point([3.637412, 30.720942]), {pivot: 16}),
  ee.Feature(ee.Geometry.Point([3.114875, 30.60754]), {pivot: 17}),
  ee.Feature(ee.Geometry.Point([3.075736, 30.684927]), {pivot: 18}),
  ee.Feature(ee.Geometry.Point([3.260787, 30.690832]), {pivot: 19}),
  ee.Feature(ee.Geometry.Point([3.342498, 30.783197]), {pivot: 20}),
  ee.Feature(ee.Geometry.Point([3.373054, 30.777297]), {pivot: 21}),
  ee.Feature(ee.Geometry.Point([3.346618, 30.845411]), {pivot: 22}),
  ee.Feature(ee.Geometry.Point([3.338378, 30.843053]), {pivot: 23}),
  ee.Feature(ee.Geometry.Point([3.480857, 30.97178]), {pivot: 24}),
  ee.Feature(ee.Geometry.Point([2.863543, 30.266648]), {pivot: 25}),
  ee.Feature(ee.Geometry.Point([3.024904, 30.183586]), {pivot: 26}),
  ee.Feature(ee.Geometry.Point([2.992289, 30.214743]), {pivot: 27}),
  ee.Feature(ee.Geometry.Point([2.986795, 30.298074]), {pivot: 28}),
  ee.Feature(ee.Geometry.Point([2.885515, 30.042517]), {pivot: 29}),
  ee.Feature(ee.Geometry.Point([2.905085, 30.04014]), {pivot: 30}),
  ee.Feature(ee.Geometry.Point([2.878992, 30.032412]), {pivot: 31}),
  ee.Feature(ee.Geometry.Point([2.873499, 30.046678]), {pivot: 32}),
  ee.Feature(ee.Geometry.Point([2.846376, 29.929518]), {pivot: 33}),
  ee.Feature(ee.Geometry.Point([2.958986, 29.966405]), {pivot: 34}),
  ee.Feature(ee.Geometry.Point([3.529322, 31.106605]), {pivot: 35}),
  ee.Feature(ee.Geometry.Point([3.519709, 31.101902]), {pivot: 36}),
  ee.Feature(ee.Geometry.Point([3.590434, 31.308044]), {pivot: 37}),
  ee.Feature(ee.Geometry.Point([3.559534, 31.234096]), {pivot: 38}),
  ee.Feature(ee.Geometry.Point([3.468897, 31.143049]), {pivot: 39}),
  ee.Feature(ee.Geometry.Point([3.557475, 31.326815]), {pivot: 40}),
  ee.Feature(ee.Geometry.Point([3.576701, 31.420616]), {pivot: 41}),
  ee.Feature(ee.Geometry.Point([3.636439, 31.500857]), {pivot: 42}),
  ee.Feature(ee.Geometry.Point([3.776514, 31.379003]), {pivot: 43}),
  ee.Feature(ee.Geometry.Point([3.626482, 31.299537]), {pivot: 44}),
  ee.Feature(ee.Geometry.Point([3.60039, 31.300711]), {pivot: 45}),
  ee.Feature(ee.Geometry.Point([3.59627, 31.303937]), {pivot: 46}),
  ee.Feature(ee.Geometry.Point([3.585284, 31.308631]), {pivot: 47}),
  ee.Feature(ee.Geometry.Point([3.539278, 31.266089]), {pivot: 48}),
  ee.Feature(ee.Geometry.Point([3.531725, 31.252001]), {pivot: 49}),
  ee.Feature(ee.Geometry.Point([3.767588, 31.495742]), {pivot: 50}),
  ee.Feature(ee.Geometry.Point([3.679011, 31.427508]), {pivot: 51}),
  ee.Feature(ee.Geometry.Point([3.669054, 31.437761]), {pivot: 52}),
  ee.Feature(ee.Geometry.Point([3.659441, 31.43571]), {pivot: 53}),
  ee.Feature(ee.Geometry.Point([3.644679, 31.444205]), {pivot: 54}),
  ee.Feature(ee.Geometry.Point([3.635752, 31.447427]), {pivot: 55}),
  ee.Feature(ee.Geometry.Point([3.624766, 31.454456]), {pivot: 56}),
  ee.Feature(ee.Geometry.Point([3.619273, 31.459435]), {pivot: 57}),
  ee.Feature(ee.Geometry.Point([3.61172, 31.471148]), {pivot: 58}),
  ee.Feature(ee.Geometry.Point([3.598673, 31.465291]), {pivot: 59}),
  ee.Feature(ee.Geometry.Point([3.745272, 31.529109]), {pivot: 60}),
  ee.Feature(ee.Geometry.Point([3.738749, 31.533791]), {pivot: 61}),
  ee.Feature(ee.Geometry.Point([3.557475, 31.570362]), {pivot: 62}),
  ee.Feature(ee.Geometry.Point([3.760378, 31.67882]), {pivot: 63}),
  ee.Feature(ee.Geometry.Point([3.761065, 31.609842]), {pivot: 64}),
  ee.Feature(ee.Geometry.Point([1.960945, 29.760978]), {pivot: 65}),
  ee.Feature(ee.Geometry.Point([1.925926, 29.73117]), {pivot: 66}),
  ee.Feature(ee.Geometry.Point([1.917686, 29.735343]), {pivot: 67}),
  ee.Feature(ee.Geometry.Point([1.903953, 29.723418]), {pivot: 68}),
  ee.Feature(ee.Geometry.Point([1.897774, 29.722225]), {pivot: 69}),
  ee.Feature(ee.Geometry.Point([1.890221, 29.71984]), {pivot: 70}),
  ee.Feature(ee.Geometry.Point([1.882667, 29.715666]), {pivot: 71}),
  ee.Feature(ee.Geometry.Point([1.855888, 29.747267]), {pivot: 72}),
  ee.Feature(ee.Geometry.Point([1.840095, 29.734151]), {pivot: 73}),
  ee.Feature(ee.Geometry.Point([2.1278, 29.856305]), {pivot: 74}),
  ee.Feature(ee.Geometry.Point([1.832542, 29.852137]), {pivot: 75}),
  ee.Feature(ee.Geometry.Point([1.814003, 29.842012]), {pivot: 76}),
  ee.Feature(ee.Geometry.Point([1.822929, 29.833673]), {pivot: 77}),
  ee.Feature(ee.Geometry.Point([1.81263, 29.826525]), {pivot: 78})
]);
var zones = pivots.map(function (f) {
  var c = f.geometry().coordinates();
  return ee.Feature(f.geometry().buffer(150), {pivot: f.get('pivot'), lon: c.get(0), lat: c.get(1)});
});
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(pivots)
  .filterDate('2019-09-01', '2026-07-01').filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 60));
var series = s2.map(function (img) {
  var scl = img.select('SCL');
  var ok = scl.neq(3).and(scl.neq(8)).and(scl.neq(9)).and(scl.neq(10));
  var idx = ee.Image.cat(img.normalizedDifference(['B8', 'B4']).rename('NDVI'),
    img.normalizedDifference(['B8', 'B5']).rename('NDRE')).updateMask(ok);
  var date = img.date().format('YYYY-MM-dd');
  return idx.reduceRegions({collection: zones.filterBounds(img.geometry()),
    reducer: ee.Reducer.mean().combine({reducer2: ee.Reducer.count(), sharedInputs: true}), scale: 20})
    .map(function (f) { return f.set('date', date); });
}).flatten().filter(ee.Filter.gt('NDVI_count', 0));
Export.table.toDrive({collection: series, description: 'ndvi_series_raw', fileFormat: 'CSV',
  selectors: ['pivot', 'lon', 'lat', 'date', 'NDVI_mean', 'NDRE_mean', 'NDVI_count']});
