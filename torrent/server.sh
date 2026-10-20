#!/bin/bash
# Simple HTTP server for torrent
while true; do
    echo -e "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<!DOCTYPE html>\n<html><head><title>Torrent</title></head><body><h1>Torrent Service Running</h1><p>Running on host port 8091.</p></body></html>" | nc -l -p 8091
    sleep 0.1
done
