from flask import Flask, render_template, jsonify, request
import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import time
import re

app = Flask(__name__)

# Cache structure to avoid making too many requests
feed_cache = {
    "data": None,
    "last_fetched": 0
}
CACHE_DURATION_SECONDS = 900 # 15 minutes

def parse_release_notes(xml_content):
    try:
        # Define namespace for Atom
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        root = ET.fromstring(xml_content)
        
        entries = []
        for entry in root.findall('atom:entry', ns):
            date_title = entry.find('atom:title', ns).text.strip()
            updated_raw = entry.find('atom:updated', ns).text.strip()
            link_elem = entry.find('atom:link', ns)
            link = link_elem.attrib.get('href') if link_elem is not None else ""
            content_elem = entry.find('atom:content', ns)
            content_html = content_elem.text if content_elem is not None else ""
            
            # Use BeautifulSoup to split by <h3> (individual updates)
            soup = BeautifulSoup(content_html, 'html.parser')
            items = []
            current_type = "Update"
            current_parts = []
            
            # Simple custom parsing to split HTML content by h3 headers
            for child in soup.children:
                if child.name == 'h3':
                    if current_parts:
                        desc_html = "".join(current_parts).strip()
                        # Clean up trailing/leading whitespace and empty tags
                        if desc_html:
                            items.append({
                                "type": current_type,
                                "description": desc_html,
                                "text_summary": BeautifulSoup(desc_html, 'html.parser').get_text().strip()
                            })
                        current_parts = []
                    current_type = child.get_text().strip()
                elif child.name:
                    current_parts.append(str(child))
                    
            if current_parts:
                desc_html = "".join(current_parts).strip()
                if desc_html:
                    items.append({
                        "type": current_type,
                        "description": desc_html,
                        "text_summary": BeautifulSoup(desc_html, 'html.parser').get_text().strip()
                    })
            
            # If no items were parsed but there is content, add as a general update
            if not items and content_html.strip():
                items.append({
                    "type": "General",
                    "description": content_html,
                    "text_summary": soup.get_text().strip()
                })
                
            entries.append({
                "date": date_title,
                "updated": updated_raw,
                "link": link,
                "items": items
            })
            
        return entries
    except Exception as e:
        print(f"Error parsing XML: {e}")
        return []

def fetch_feed(force=False):
    current_time = time.time()
    if not force and feed_cache["data"] and (current_time - feed_cache["last_fetched"] < CACHE_DURATION_SECONDS):
        return feed_cache["data"], True # Return cached data
    
    url = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        parsed_data = parse_release_notes(response.content)
        if parsed_data:
            feed_cache["data"] = parsed_data
            feed_cache["last_fetched"] = current_time
            return parsed_data, False
    except Exception as e:
        print(f"Error fetching feed: {e}")
        # If fetch fails, fallback to cache if available
        if feed_cache["data"]:
            return feed_cache["data"], True
        
    return [], False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/release-notes')
def get_release_notes():
    force = request.args.get('refresh', 'false').lower() == 'true'
    data, from_cache = fetch_feed(force=force)
    return jsonify({
        "success": True,
        "from_cache": from_cache,
        "last_fetched": feed_cache["last_fetched"],
        "entries": data
    })

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
