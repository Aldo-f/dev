#!/bin/bash
# Simple HTTP server for urbanfix (use port 8080 to avoid permission issues)
while true; do
    echo -e "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<!DOCTYPE html>\n<html><head><title>Urbanfix</title></head><body><h1>Urbanfix Service Running</h1><p>Running on host port 8080.</p></body></html>" | nc -l -p 8080
    sleep 0.1
done
