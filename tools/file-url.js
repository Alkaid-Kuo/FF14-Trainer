// 把檔案路徑（相對或絕對、Windows 或 Linux）變成瀏覽器能開的網址
const path = require('path'); const { pathToFileURL } = require('url');
exports.fileUrl = (file) => pathToFileURL(path.resolve(file)).href;
