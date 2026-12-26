#!/bin/sh
# Joins the shader library and the runtime into ../cake.js
cd "$(dirname "$0")" && { echo '/* Built by src/build.sh from src/lib.glsl.js and src/runtime.js. Edit those. */'; cat lib.glsl.js runtime.js; } > ../cake.js
