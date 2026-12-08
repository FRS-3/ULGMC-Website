# ULGMC-Website
Test site creation for a new ULGMC wbsite 

You can check the look of the website from the following links: 

First run these commands in order in a terminal 

ULGMC-Website
1. cd path/to/repository/ULGMC-Website
2. mac : python3 -m http.server 8000
2. windows: python -m http.server 8000

mainpage: http://localhost:8000

huts: http://localhost:8000/huts.html

The links above only work on local machines

The following link is the site when you push to github 

Mainpage: https://frs-3.github.io/ULGMC-Website/

Some webpages link back to the old website. This will need to be udpated after the AGM 

# Photo Carousel 

Upload photos to the image folder then run this line in the terminal. This will convert from HEIC to JPG. 

bash convert_photos.sh

To update the photo carousel run the following line in terminal 

python3 build_gallery.py 


# Building meets section 

To build the meets section run this in the terminal: 

python meets_section/build_meets.py   

