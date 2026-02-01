#!/bin/bash

# Test the Neural Text Analyzer service

BASE_URL="${1:-http://localhost:8000}"

echo "Testing Neural Text Analyzer at $BASE_URL"
echo "=========================================="

echo ""
echo "Health Check:"
curl -s "$BASE_URL/health" | python3 -m json.tool

echo ""
echo "Hebrew Analysis:"
curl -s -X POST "$BASE_URL/analyze/hebrew" \
  -H "Content-Type: application/json" \
  -d '{"input": "הילדים אכלו גלידה בגינה"}' | python3 -m json.tool

echo ""
echo "German Analysis:"
curl -s -X POST "$BASE_URL/analyze/german" \
  -H "Content-Type: application/json" \
  -d '{"input": "Donaudampfschifffahrt"}' | python3 -m json.tool

echo ""
echo "Done!"
