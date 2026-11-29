FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html cad.html ui.css ui.js mobichair-mark.svg favicon.ico apple-touch-icon.png icon-192.png icon-512.png site.webmanifest /usr/share/nginx/html/
COPY cadparts /usr/share/nginx/html/cadparts
EXPOSE 80
