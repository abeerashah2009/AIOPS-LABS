FROM nginxinc/nginx-unprivileged:1.27-alpine
ARG BUILD_LABEL=release
USER 0
RUN apk upgrade --no-cache
COPY index.html /usr/share/nginx/html/index.html
RUN sed -i "s/__LABEL__/${BUILD_LABEL}/" /usr/share/nginx/html/index.html
USER 101
EXPOSE 8080
