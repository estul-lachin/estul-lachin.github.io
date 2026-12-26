"use strict";
(function () {
  var p = location.pathname;
  if (p === "/about" || p.indexOf("/about/") === 0) {
    location.replace("/#about");
  } else if (
    p === "/detections" || p.indexOf("/detections/") === 0 ||
    p === "/investigations" || p.indexOf("/investigations/") === 0 ||
    p === "/writing" || p.indexOf("/writing/") === 0 ||
    p === "/labs" || p.indexOf("/labs/") === 0
  ) {
    location.replace("/");
  }
})();
