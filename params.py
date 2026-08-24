############################################################################
#
# params.py - Rev 1.0
# Copyright (C) 2021-6 by Joseph B. Attili, joe DOT aa2il AT gmail DOT com
#
# Command line parameters for pyRig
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
import argparse
from rig_io.ft_tables import CONNECTIONS,RIGS
from settings import *

################################################################################

# Structure to contain processing params
class PARAMS:
    def __init__(self):

        # Process command line args
        # Can add required=True to anything that is required
        arg_proc = argparse.ArgumentParser()
        arg_proc.add_argument("-rig", help="Connection Type",
                              type=str,default=["ANY"],nargs='+',
                              choices=CONNECTIONS+['NONE']+RIGS)
        arg_proc.add_argument("-port", help="Rig connection Port",
                              type=int,default=0)
        arg_proc.add_argument("-rotor", help="Rotor connection Type",
                      type=str,default="NONE",
                      choices=['DIRECT','HAMLIB','NONE'])
        arg_proc.add_argument("-port2", help="Rotor connection Port",
                              type=int,default=0)
        arg_proc.add_argument('-rear', action='store_true',
                              help='Audio input is via rear USB')
        arg_proc.add_argument('-mem', action='store_true',
                              help='Refresh mem channel database for this rig')
        arg_proc.add_argument('-azel', action='store_true',
                              help='Rotor is az-el (az-only is default)')
        args = arg_proc.parse_args()

        self.RIG_CONNECTION   = args.rig[0]
        if len(args.rig)>=2:
            self.RIG       = args.rig[1]
        else:
            self.RIG       = None
        self.MEM              = args.mem
        self.REAR             = args.rear
        self.PORT             = args.port
        self.ROTOR_CONNECTION = args.rotor
        self.PORT2            = args.port2
        if self.ROTOR_CONNECTION=='HAMLIB' and self.PORT2==0:
            self.PORT2        = 4533
        
        #self.PANADAPTOR       = False
        self.AZ_ONLY          = not args.azel

        # Read config file
        self.RCFILE=os.path.expanduser("~/.keyerrc")
        self.SETTINGS=None
        try:
            with open(self.RCFILE) as json_data_file:
                self.SETTINGS = json.load(json_data_file)
        except:
            print(self.RCFILE,' not found - need call!\n')
            s=SETTINGS(None,self)
            while not self.SETTINGS:
                try:
                    s.win.update()
                except:
                    pass
                time.sleep(.01)
            print('Settings:',self.SETTINGS)

        #sys,exit(0)

        
