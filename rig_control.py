############################################################################
#
# rig_control.py - Rev 1.0
# Copyright (C) 2021-6 by Joseph B. Attili, joe DOT aa2il AT gmail DOT com
#
# Portion of GUI related to rig controls
#
# To Do - there are other versions of this in this suite - combine them.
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

from widgets_qt import QTLIB
exec('from '+QTLIB+'.QtWidgets import QWidget,QGridLayout,QButtonGroup,QLabel,QRadioButton,QSlider,QLineEdit,QPushButton')
exec('from '+QTLIB+'.QtCore import Qt')

from rig_io.ft_tables import ALL_BANDS,FTDX_MODES2
#from rig_io.socket_io import *
from utilities import freq2band

################################################################################

class RIG_CONTROL():
    def __init__(self,parent,P,new_tab=True):
        self.P    = P
        self.sock = P.sock
        if self.sock.connection == 'NONE':
            return None

        # Create a new tab or window
        self.tab1 = QWidget()
        if new_tab:
            parent.addTab(self.tab1,'Rig Ctrl')
            self.visible = True
        else:
            self.tab1.hide()
            self.visible = False
            #self.tab1.resize( 1000,1000 )
            self.tab1.setWindowTitle("Rig Control")
        grid = QGridLayout()
        self.tab1.setLayout(grid)
            
        # Create buttons to select operating band
        row=0
        col=1
        band_group=QButtonGroup(self.tab1)
        lab = QLabel("Band:")
        grid.addWidget(lab,row,0)
        self.band_buttons={};
        #bb = str( self.sock.get_band() )+'m'
        frq = 1e-6*self.sock.get_freq() 
        bb  = freq2band(frq)
        print('bb=',bb)

        #ALL_BANDS=CONTEST_BANDS + NON_CONTEST_BANDS
        #if self.P.sock.rig_type2=='FT991a' or \
        #   self.P.sock.rig_type2 in ['IC9700'] or \
        #   self.P.sock.rig_type2=='Dummy':
        #    ALL_BANDS.append('2m')
        #    ALL_BANDS.append('70cm')

        print('ALL_BANDS=',ALL_BANDS)
        for b in ALL_BANDS:
            print('\tb=',b)
            if b=='60m':
                row+=1
                col =1
            self.band_buttons[b] = QRadioButton(b)
            if b==bb:
                self.band_buttons[bb].setChecked(True)
            self.band_buttons[b].toggled.connect(self.bandCB)
            band_group.addButton(self.band_buttons[b])
            grid.addWidget(self.band_buttons[b] ,row,col)
            col += 1

        # Create buttons to select mode
        row += 1
        col  = 1
        mode_group=QButtonGroup(self.tab1)
        lab = QLabel("Mode:")
        grid.addWidget(lab,row,0)
        self.mode_buttons={};
        for m in FTDX_MODES2:
            self.mode_buttons[m] = QRadioButton(m)
            self.mode_buttons[m].toggled.connect(self.modeCB)
            mode_group.addButton(self.mode_buttons[m])
            grid.addWidget(self.mode_buttons[m] ,row,col)
            col += 1

        # Create buttons to select antenna
        if self.P.sock.rig_type2=='FTdx3000':
            row += 1
            col  = 1
            lab = QLabel("Antenna:")
            grid.addWidget(lab,row,0)
            self.ant_buttons={};
            for a in FTDX_ANTENNAS:
                self.ant_buttons[a] = QRadioButton(a)
                self.ant_buttons[a].toggled.connect(self.antCB)
                grid.addWidget(self.ant_buttons[a] ,row,col)
                col += 1

        # Slider to adjust output power
        row += 1
        col  = 0
        lab = QLabel("TX Power:")
        grid.addWidget(lab,row,col)
        self.pwr_slider = QSlider(Qt.Orientation.Horizontal)
        self.pwr_slider.setMinimum(5)
        self.pwr_slider.setMaximum(100)
        self.pwr_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.pwr_slider.setTickInterval(25)
        self.pwr_slider.valueChanged.connect(self.powerCB)
        grid.addWidget(self.pwr_slider,row,col+1,1,4)
        self.pwr_txt = QLineEdit()
        grid.addWidget(self.pwr_txt,row,col+5)
        
        # Slider to adjust mic gain
        row += 1
        col  = 0
        lab = QLabel("Mic Gain:")
        grid.addWidget(lab,row,col)
        self.mic_slider = QSlider(Qt.Orientation.Horizontal)
        self.mic_slider.setMinimum(0)
        self.mic_slider.setMaximum(100)
        self.mic_slider.setValue(20)
        self.mic_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.mic_slider.setTickInterval(25)
        self.mic_slider.valueChanged.connect(self.gainCB)
        grid.addWidget(self.mic_slider,row,col+1,1,4)
        self.mic_txt = QLineEdit()
        grid.addWidget(self.mic_txt,row,col+5)

        # Slider to adjust speech proc level
        row += 1
        col  = 0
        lab = QLabel("Proc:")
        grid.addWidget(lab,row,0)
        self.proc_slider = QSlider(Qt.Orientation.Horizontal)
        self.proc_slider.setMinimum(0)
        self.proc_slider.setMaximum(100)
        self.proc_slider.setValue(30)
        self.proc_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.proc_slider.setTickInterval(25)
        self.proc_slider.valueChanged.connect(self.procCB)
        grid.addWidget(self.proc_slider,row,col+1,1,4)
        self.proc_txt = QLineEdit()
        grid.addWidget(self.proc_txt,row,col+5)

        col+=6
        self.proc_btn = QPushButton('Proc On/Off')
        self.proc_btn.setToolTip('Toggle Speech Processor')
        self.proc_btn.setCheckable(True)
        self.proc_btn.clicked.connect(self.ToggleProc)
        grid.addWidget(self.proc_btn,row,col)
                
        # Slider to adjust monitor level
        row += 1
        col  = 0
        lab = QLabel("Monitor:")
        grid.addWidget(lab,row,0)
        self.mon_slider = QSlider(Qt.Orientation.Horizontal)
        self.mon_slider.setMinimum(0)
        self.mon_slider.setMaximum(100)
        self.mon_slider.setValue(30)
        self.mon_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.mon_slider.setTickInterval(25)
        self.mon_slider.valueChanged.connect(self.monitorCB)
        grid.addWidget(self.mon_slider,row,col+1,1,4)
        self.mon_txt = QLineEdit()
        grid.addWidget(self.mon_txt,row,col+5)

        col+=6
        self.mon_btn = QPushButton('Monitor On/Off')
        self.mon_btn.setToolTip('Toggle Monitor')
        self.mon_btn.setCheckable(True)
        self.mon_btn.clicked.connect(self.ToggleMonitor)
        grid.addWidget(self.mon_btn,row,col)
        
        # Check current rig monitor status
        if self.P.POWERED_UP:
            onoff,gain=self.P.sock.monitor_level(-1,VERBOSITY=1)
            self.P.sock.monitor_level(gain)

        # Slider to adjust squelch
        row += 1
        col  = 0
        lab = QLabel("Squelch Level:")
        grid.addWidget(lab,row,col)
        self.squelch_slider = QSlider(Qt.Orientation.Horizontal)
        self.squelch_slider.setMinimum(0)
        self.squelch_slider.setMaximum(100)
        self.squelch_slider.setValue(20)
        self.squelch_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.squelch_slider.setTickInterval(25)
        self.squelch_slider.valueChanged.connect(self.squelchCB)
        grid.addWidget(self.squelch_slider,row,col+1,1,4)
        self.squelch_txt = QLineEdit()
        grid.addWidget(self.squelch_txt,row,col+5)
        
        # Misc buttons
        row += 1
        col  = 0
        self.btn1 = QPushButton('Contest Mode')
        self.btn1.setToolTip('Toggle Wide/Narrow Filters')
        self.btn1.setCheckable(True)
        self.btn1.clicked.connect(self.ToggleContestMode)
        grid.addWidget(self.btn1,row,col)
        
        col += 1
        self.btn2 = QPushButton('Reset Clarifier')
        self.btn2.setToolTip('Reset Clarifier')
        self.btn2.clicked.connect(lambda: ClarReset(self) )
        grid.addWidget(self.btn2,row,col)
        
        col += 1
        self.btn3 = QPushButton('<<')
        self.btn3.setToolTip('Lower sub-band edge')
        self.btn3.clicked.connect(lambda: SetSubBand(self,1) )
        grid.addWidget(self.btn3,row,col)
        
        col += 1
        self.btn4 = QPushButton('||')
        self.btn4.setToolTip('Middle of Lower sub-band')
        self.btn4.clicked.connect(lambda: SetSubBand(self,2) )
        grid.addWidget(self.btn4,row,col)
        
        col += 1
        self.btn5 = QPushButton('>>')
        self.btn5.setToolTip('Upper sub-band edge')
        self.btn5.clicked.connect(lambda: SetSubBand(self,3) )
        grid.addWidget(self.btn5,row,col)

        col += 1
        self.btn6 = QPushButton('Adjust Mic')
        self.btn6.setToolTip('Adjust Mic Gain')
        self.btn6.clicked.connect(lambda: Auto_Adjust_Mic_Gain(self) )
        grid.addWidget(self.btn6,row,col)
        
        # Buttons to manipulate VFO
        row += 1
        col  = 0
        self.btn10 = QPushButton('VFO A')
        self.btn10.setToolTip('VFO A')
        self.btn10.clicked.connect(lambda: SetVFO(self,'A') )
        grid.addWidget(self.btn10,row,col)

        col += 1
        self.btn11 = QPushButton('VFO B')
        self.btn11.setToolTip('VFO B')
        self.btn11.clicked.connect(lambda: SetVFO(self,'B') )
        grid.addWidget(self.btn11,row,col)

        col += 1
        self.btn12 = QPushButton('A->B')
        self.btn12.setToolTip('Copy A to B')
        self.btn12.clicked.connect(lambda: SetVFO(self,'A->B') )
        grid.addWidget(self.btn12,row,col)

        col += 1
        self.btn13 = QPushButton('B->A')
        self.btn13.setToolTip('Copy B to A')
        self.btn13.clicked.connect(lambda: SetVFO(self,'B->A') )
        grid.addWidget(self.btn13,row,col)

        col += 1
        self.btn14 = QPushButton('A<->B')
        self.btn14.setToolTip('Swap A&B')
        self.btn14.clicked.connect(lambda: SetVFO(self,'A<->B') )
        grid.addWidget(self.btn14,row,col)

        # Init rig controls
        self.rig_status()
        return

    # Routine to determine which of a group of radio buttons is clicked
    def clicked(self,rbs):
        #print 'RADIO BUTTONS:',rbs
        for b in rbs:
            #print b
            if rbs[b].isChecked():
                print(b+" is Checked")
                return b

        print('No buttons checked')
        return ''

    # Callback for band selection radio buttons group
    def bandCB(self):
        #print 'bandCB...'
        b = self.clicked(self.band_buttons)
        if b!=self.band:
            m = self.clicked(self.mode_buttons)
            if self.P.PANADAPTOR:
                df = self.P.PAN_BW/2000.
            else:
                df=0
            print('bandCB:  b=',b,'m=',m,'   df=',df)
            SelectBand(self,b,m,df)
            if self.sock.connection=='HAMLIB':
                # The rig can be slow to respond to changes so just assume it worked
                self.band = b
                self.band_buttons[self.band].setChecked(True)
            else:
                try:
                    self.rig_status()
                except:
                    print('BANDCB - Error in rig_status - giving up')

    # Callback for band selection radio buttons group
    def modeCB(self):
        m = self.clicked(self.mode_buttons)
        if m!=self.mode:
            b = self.clicked(self.band_buttons)
            SelectMode(self,b,m)
            self.band = b
            self.mode = m
        
    # Callback for antenna selection radio buttons group
    def antCB(self):
        a = self.clicked(self.ant_buttons)
        if a!=self.ant:
            SelectAnt(self,a[-1])
            self.ant = a
        
    # Function to read rig status and update control buttons accordingly
    def rig_status(self,VERBOSITY=0):
        ps=self.sock.power_switch(-1)
        if VERBOSITY>0:
            print('RIG_STATUS: ps=',ps)
        if ps==0:
            return

        if VERBOSITY>0:
            print('RIG_STATUS: band=',self.sock.band)
        if 0:
            b=self.sock.get_band(self.sock.freq * 1e-6)
            print('\tb=',b,self.sock.freq)
        if self.sock.band=='MW':
            self.band='160m'
        elif self.sock.band=='AIR':
            self.band='2m'
        else:
            self.band = self.sock.band
        if self.band:
            self.band_buttons[self.band].setChecked(True)

        self.mode,bw = self.sock.get_mode(VERBOSITY=0)
        if VERBOSITY>0:
            print('RIG_STATUS: mode=',self.mode,'\tbw=',bw)
        if self.mode in ['PSK-U','PKT-U','PKTUSB','DATA-U']:
            self.mode='RTTY'
        if self.mode=='CWR':
            self.mode='CW'
        if self.mode=='SSB':
            print('freq=',self.sock.freq)
            if self.sock.freq<10e6:
                self.mode='LSB'
            else:
                self.mode='USB'
        self.mode_buttons[self.mode].setChecked(True)

        self.ant = 'Ant'+ str( self.sock.get_ant() )
        if self.P.sock.rig_type2=='FTdx3000':
            self.ant_buttons[self.ant].setChecked(True)
        if VERBOSITY>0:
            print('RIG_STATUS: ant=',self.ant)

        #print('\n+++++++++ RIG_STATUS: Reading tx power ...')
        p = self.P.sock.tx_power(-1,VERBOSITY=0)
        #print('\t... setting slider to',p)
        self.pwr_slider.setValue(p)
        self.pwr_txt.setText( "{0:,d} W".format(p) )
        if VERBOSITY>0:
            print('RIG_STATUS: tx pwr=',p)
        
        p = self.P.sock.squelch_level(-1,VERBOSITY=0)
        self.squelch_slider.setValue(p)
        self.squelch_txt.setText( "{0:,d}".format(p) )
        if VERBOSITY>0:
            print('RIG_STATUS: squelch=',p)

        onoff,lvl = self.P.sock.monitor_level(-1,VERBOSITY=0)
        self.mon_slider.setValue(lvl)
        self.mon_txt.setText( "{0:,d}".format(lvl) )
        self.mon_btn.setChecked(onoff)
        if onoff:
            self.mon_btn.setText('Turn Monitor OFF')
        else:
            self.mon_btn.setText('Turn Monitor ON')
        if VERBOSITY>0:
            print('RIG_STATUS: monitor=',lvl)

        onoff,lvl = self.P.sock.proc_level(-1,VERBOSITY=0)
        self.proc_slider.setValue(lvl)
        self.proc_txt.setText( "{0:,d}".format(lvl) )
        self.proc_btn.setChecked(onoff)
        if onoff:
            self.proc_btn.setText('Turn Proc OFF')
        else:
            self.proc_btn.setText('Turn Proc ON')
        if VERBOSITY>0:
            print('RIG_STATUS: proc=',lvl)

        p = self.P.sock.mic_settings(-1,VERBOSITY=0)
        if VERBOSITY>0:
            print('RIG_STATUS: mic=',p)
        if p!=None:
            self.mic_slider.setValue(p)
            self.mic_txt.setText( "{0:,d}".format(p) )
        
        self.ContestMode=False
        
    # Callback for Proc Button
    def ToggleProc(self):
        onoff,gain=self.P.sock.proc_level(-1)
        print("TOGGLE PROC - Current status: onoff=",onoff,'\tlevel=',gain)
        if not onoff:
            self.P.sock.proc_level(gain)
            self.proc_btn.setText('Turn Proc OFF')
            self.proc_btn.setChecked(True)
        else:
            self.P.sock.proc_level(0)
            self.proc_btn.setText('Turn Proc ON')
            self.proc_btn.setChecked(False)
    
    # Callback for Monitor Button
    def ToggleMonitor(self):
        onoff,gain=self.P.sock.monitor_level(-1)
        print("TOGGLE MONITOR - Current status: onoff=",onoff,'\tlevel=',gain)
        if not onoff:
            self.P.sock.monitor_level(gain)
            self.mon_btn.setText('Turn Monitor OFF')
            self.mon_btn.setChecked(True)
        else:
            self.P.sock.monitor_level(0)
            self.mon_btn.setText('Turn Monitor ON')
            self.mon_btn.setChecked(False)
    
    # Callback for Contest Mode
    def ToggleContestMode(self):
        self.ContestMode = not self.ContestMode
        print("Content mode=",self.ContestMode)
        SetFilter(self)
    
    # Callback for tx power slider
    def powerCB(self,iopt=None):
        #print("=========== powerCB: iopt=",iopt)
        if iopt<0:
            p=self.P.sock.tx_power(-1,VERBOSITY=1)
            self.pwr_slider.setValue(p)
            #print('\tslider set=',p)
        else:
            p = self.pwr_slider.value()
            #print('\tslider read=',p)
            self.P.sock.tx_power(p,99,VERBOSITY=1)
        self.pwr_txt.setText( "{0:,d} W".format(p) )
        
    # Callback for mic gain slider
    def gainCB(self,iopt=None):
        if iopt==-1:
            gain = self.P.sock.mic_setting(None,0)
            self.mic_slider.setValue(gain)
        else:
            gain = self.mic_slider.value()
            self.P.sock.mic_settings(gain,VERBOSITY=0)
        self.mic_txt.setText( "{0:,d}".format(gain) )
        
    # Callback for squelch slider
    def squelchCB(self,iopt=None):
        print('SQUELCHCB: iopt=',iopt)
        if iopt<0:
            print('SQUELCHCB: iopt=',iopt,'\tReading ...')
            lvl = self.P.sock.squelch_level(-1,VERBOSITY=1)
            self.squelch_slider.setValue(lvl)
        else:
            lvl = self.squelch_slider.value()
            print('SQUELCHCB: iopt=',iopt,'\tSetting ...',lvl)
            self.P.sock.squelch_level(lvl,VERBOSITY=0)
        self.squelch_txt.setText( "{0:,d}".format(lvl) )
        
    # Callback for monitor level slider
    def monitorCB(self,iopt=None):
        if iopt<0:
            onoff,lvl = self.P.sock.monitor_level(-1,VERBOSITY=1)
            self.mon_slider.setValue(lvl)
        else:
            lvl = self.mon_slider.value()
            self.P.sock.monitor_level(lvl,VERBOSITY=0)
        self.mon_txt.setText( "{0:,d}".format(lvl) )
        
    # Callback for proc level slider
    def procCB(self,iopt=None):
        if iopt<0:
            onoff,lvl = self.P.sock.proc_level(-1,VERBOSITY=1)
            self.proc_slider.setValue(lvl)
        else:
            lvl = self.proc_slider.value()
            self.P.sock.proc_level(lvl,VERBOSITY=0)
        self.proc_txt.setText( "{0:,d}".format(lvl) )
        
        
