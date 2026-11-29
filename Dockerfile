FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html cad.html ui.css ui.js mobichair-mark.svg /usr/share/nginx/html/
COPY cadparts /usr/share/nginx/html/cadparts
EXPOSE 80
