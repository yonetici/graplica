const path = require("node:path");
const bundle = path.resolve(process.argv[2] || ".");
require(path.join(bundle, "examples", "scheduling-app", "confirm.test.cjs"));
