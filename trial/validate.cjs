const validator = require("gltf-validator");
const bytes = require("node:fs").readFileSync(process.argv[2]);
validator.validateBytes(new Uint8Array(bytes)).then(report => {
  console.log(JSON.stringify(report,null,2));
  process.exitCode = report.issues.numErrors ? 1 : 0;
}).catch(error => { console.error(error); process.exitCode = 1; });
