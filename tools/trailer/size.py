# size.py W H: the strip between the black bars of a W by H film (1 to 2.39), drawn 6 per cent too wide on every axis so that nothing new is seen at its edge, and with twice as many pixels as the film shows (cut.py makes it smaller again): tubes of light,
# railings and the outlines of people who walk stand without steps. Above 1920 by 1200 the program draws fewer pixels than it shows, so this takes hardly longer. Prints "w h seen", for --size and FILMSEEN
import sys
W,H=int(sys.argv[1]),int(sys.argv[2]); WIDE=1.06; FINE=2**.5; bar=round((H-W/2.39)/2); h=H-2*bar
w=round(W*WIDE*FINE/2)*2; k=round(h*WIDE*FINE/2)*2; print(w,k,'%.5f'%(k/FINE/H))
