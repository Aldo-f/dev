#!/bin/bash
# Wordpress backend for stantonius.usful.duckdns.org
# This is a simple wordpress setup for testing

# Create wordpress container script
cat > /home/aldo/dev/05-media-wordpress/docker-compose.yml << 'EOF'
services:
  wordpress:
    image: wordpress:6.5-php8.2-apache
    container_name: wordpress
    restart: unless-stopped
    ports:
      - "4001:80"
    volumes:
      - ./wp-content:/var/www/html/wp-content
    networks:
      - traefik_net

networks:
  traefik_net:
    external: true
EOF

# Create minimal wp-content for testing
mkdir -p /home/aldo/dev/05-media-wordpress/wp-content
cat > /home/aldo/dev/05-media-wordpress/wp-content/index.php << 'EOF'
<?php
<?php
header("Location: https://stantonius.aldof.duckdns.org");
?>
EOF

echo "Wordpress backend prepared for stantonius.usful.duckdns.org (port 4001)"