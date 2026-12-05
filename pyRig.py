#!/usr/bin/env -S uv run --script
#
# OLD: !/usr/bin/python3 -u
############################################################################
#
# pyRig.py - Rev 1.0
# Copyright (C) 2021-6 by Joseph B. Attili, joe DOT aa2il AT gmail DOT com
#
# Gui for remote rig & rotor control.  This is rather primative right now.
# Flrig is much better but I mainly want a rotor controller.  Need to spend
# more time flushing out flrig.
#
# Sample usage:
#     pyRig.py -rig DIRECT FTdx3000
#
# To Do:
#    - Widen Filters? 1800 Hz now?
#    - Filter doesn't match WF (waterfall?)
#    - Mode doesn't stay on USB when selected?
#
############################################################################
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
############################################################################

import sys,os
from widgets_qt import QTLIB
exec('from '+QTLIB+'.QtWidgets import QMainWindow,QApplication,QWidget,QGridLayout,QTabWidget,QPushButton')
exec('from '+QTLIB+'.QtCore import QTimer')
from params import *
from pprint import pprint
import rig_io.socket_io as socket_io
import functools
from rig_common import *
from rig_control import *
from rotor_control import *
from keypad import *
from watchdog import *
from fileio import read_csv_file
from rig_io.presets import read_mem_yaesu,read_mem_icom,read_mem_chan_icom
from utilities import freq2band

################################################################################

# Function to read rig memory channels
def read_rig_mem_channels(P):

    if P.sock.rig_type2 in ['FTdx3000','FT991a']:
        nchan=117
        BANDS=['6m']
    elif P.sock.rig_type2 in ['IC9700']:
        nchan=99
        BANDS=['2m','70cm','23cm']
        #BANDS=['2m']
    else:
        print('Oooops - no ability to read mem channels for this rig')
        return []
    
    fname=P.sock.rig_type2+'_Mem_Chans.csv'
    if P.MEM or not os.path.exists(fname):
        fp=open(fname,'w')
        line='chan,tag,band,freq,mode,shift,CTCSS,PL\n'
        fp.write(line)
        
        MEM_CHANS=[]
        for band in BANDS:
            for chan in range(nchan):
                if P.sock.rig_type2 in ['FTdx3000','FT991a']:
                    mem=read_mem_yaesu(P,chan,VERBOSITY=0)
                elif P.sock.rig_type2 in ['IC9700']:
                    mem=read_mem_chan_icom(P,chan,band,VERBOSITY=0)
                print('\nchan=',chan,'\tmem=',mem)
                if mem:
                    if mem.band==None:
                        mem.band=freq2band(.001*mem.freq)
                    print('\tchan=',chan,mem.chan,'\ttag=',mem.tag,'\tfreq=',mem.freq,
                          '\tband=',mem.band,'\tmode=',mem.mode)
                    MEM_CHANS.append(mem)
                    line=str(mem.chan)+','+str(mem.tag)+','+ \
                        str(mem.band)+','+str(mem.freq)+','+str(mem.mode)+','+ \
                        str(mem.shift)+','+str(mem.ctcss)+','+str(mem.tone)+'\n'
                    fp.write(line)
                else:
                    print('Mem channel not programmed')
                
        fp.close()
        #sys,exit(0)

    else:
        MEM_CHANS,hdr=read_csv_file(fname,DICT=True)
        #print(hdr)
        #print(MEM_CHANS,type(MEM_CHANS))
                
    print(' ')
    nchan=0
    for mem in MEM_CHANS:
        if mem.tag=='':
            #mem.tag=str(int(float(mem.freq)))+' '+mem.mode
            #formatted_number = f"{number:,}"
            n=int(float(mem.freq))
            mem.tag=f"{n:,} - {mem.mode}"

        print(nchan,':\tchan=',mem.chan,'\ttag=',mem.tag,'\tband=',mem.band,'\tfreq=',mem.freq,'\tmode=',mem.mode)
        nchan+=1
    #sys.exit(0)        

    return MEM_CHANS

################################################################################

# The top-level GUI 
class pyRIG_GUI(QMainWindow):
    def __init__(self,P):
        super(pyRIG_GUI, self).__init__()
        self.P=P

        self.win = QWidget()
        self.win.setWindowTitle("pyRig by AA2IL")
        #self.win.resize(600, 400)
        self.grid = QGridLayout()
        self.win.setLayout(self.grid)
        self.win.show()
        
        # Create holder for tabs
        row=0
        col=0
        self.tabs = QTabWidget()
        self.grid.addWidget(self.tabs, row,col)

        # Add button to exit app
        if False:
            row+=1
            col=0
            self.btn2 = QPushButton('Quit') 
            self.btn2.setToolTip('Click to Quit pyRig')
            self.btn2.clicked.connect(self.Quit)
            self.grid.addWidget(self.btn2,row,col,1,1)
        
        # Tab for most common rig function
        self.rig_common = RIG_COMMON(self.tabs,P)
        
        # Tab to control rig in more detail
        self.rig_ctrl = RIG_CONTROL(self.tabs,P)

        # Tab to control vfos in more detail
        self.rig_vfos = RIG_VFOS(self.tabs,P)

        # Tab for the key pad
        if self.P.sock.rig_type2=='FTdx3000' or self.P.sock.rig_type2=='FT991a':
            self.key_pad = KEY_PAD(self.tabs,P)

        # Tab to control rotor
        self.rotor_ctrl = ROTOR_CONTROL(self.tabs,P)
        if not P.sock.active:
            self.tabs.setCurrentIndex(self.tabs.count()-1)

    def Quit(self):
        print('Bye Bye!')
        sys.exit(0)

################################################################################

if __name__ == '__main__':
    print("\n\n***********************************************************************************")
    print("\nStarting pyRig  ...")
    P=PARAMS()
    print("\nP=",end=' ')
    pprint(vars(P))

    # Open connection to rig
    print('\n=============== Opening connection to rig ....')
    P.sock = socket_io.open_rig_connection(P.RIG_CONNECTION,0,P.PORT,0,'RIG',rig=P.RIG)
    if not P.sock.active and P.sock.connection!='NONE':
        print('*** No connection available to rig ***')
        sys.exit(0)
    else:
        print('Opened socket to:',P.sock.rig_type,P.sock.rig_type1,P.sock.rig_type2)

    # Read rig memory channels
    P.MEM_CHANS=read_rig_mem_channels(P)
    
    # Open connection to rotor
    print('\n=============== Opening connection to rotor ....')
    P.sock2 = socket_io.open_rig_connection(P.ROTOR_CONNECTION,0,P.PORT2,0,'ROTOR')
    if not P.sock2.active and P.sock2.connection!='NONE':
        print('*** No connection available to rotor ***')
        sys.exit(0)

    # Create application and gui
    print('\n=============== Creating App ....')
    P.app     = QApplication(sys.argv)
    print('\n=============== Creating Monitor ....')
    P.monitor = WatchDog(P,2000,VERBOSITY=0)
    print('\n=============== Creating Gui ....')
    P.gui     = pyRIG_GUI(P)

    # Event loop
    print('\n=============== Mainloop ...')
    sys.exit(P.app.exec())

