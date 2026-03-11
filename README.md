# Music Metadata Collector

Collect album metadata from MusicBrainz.

## Features

- find oldest release
- extract genres (sorted by popularity)
- track list
- label
- country
- export to CSV

## Example Output

artist,album,year,genres,tracks  
Miles Davis,Kind of Blue,1959,jazz;modal jazz;cool jazz,5

## Usage

python album_metadata.py input.txt

## Input Example

Miles Davis,Kind of Blue  
Pink Floyd,Animals

## Output

metadata.csv

## Example

Input (album_list.txt)

Pink Floyd - Animals  
Miles Davis - kind of Blue  
  
Output (albums.csv)  
  
artist,album,year,genres,tracks  
Miles Davis,Kind of Blue,1959,jazz;modal jazz;cool jazz,5  
Pink Floyd,Animals,1977,progressive rock,5  

## Example files

See:  
  
album_list.txt  
albums.csv
