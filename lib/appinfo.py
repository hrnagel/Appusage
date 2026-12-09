#!/usr/bin/env python3

import os
from fnmatch import fnmatch
import configparser

softwareDirs        = []
softwareDirPatterns = []
mappings            = []

# ******************************************************************************

def init(config, section, rootDir):
  global softwareDirs, softwareDirPatterns, mappings

  # Read the list of directories where software is installed
  if config.has_option(section, "softwareDirs"):
    list = config.get(section, "softwareDirs").strip().split(',')
    for item in list:
      softwareDir = item.strip()

      # Create the software directory pattern
      if not softwareDir.endswith('/'):
        softwareDir += '/'
      softwareDirPattern = softwareDir + '*'

      softwareDirs.append(softwareDir)
      softwareDirPatterns.append(softwareDirPattern)

  # Read the categories file with a list of mappings of regular patterns
  # to application names.
  cfgFile = rootDir + 'etc/categories'
  if os.path.exists(cfgFile):
    for line in open(cfgFile):
      # Remove the ending newline character
      line = line.rstrip('\n')

      # Split the line into tab separated words
      words = line.split('\t')
      if len(words) < 2: # Skip empy lines
        continue

      rule = words[0].strip()
      category = words[len(words)-1].strip() 

      # Method
      #   1     in
      #   2     startswith
      #   3     endswith
      #   4     fnmatch
      #   5     exact
      if '?' in rule:
        method = 4
      elif rule.startswith('*'):
        if rule.endswith('*'):
          method = 1
        else:
          method = 3
      elif rule.endswith('*'):
        method = 2
      else:
        method = 5

      # Remove * from rules
      if method < 4:
        rule = rule.strip('*')
      
      # Multiple tabs separate the pattern and the appname, so store 
      # the first and the last word in a tuple
      mapping = (method, rule, category)

      mappings.append(mapping)

# ******************************************************************************

# Finds the name of the application to which the executable belongs
def getAppName(path):
  global softwareDirs, softwareDirPatterns, mappings

  # Search for the main software directories in the path
  for i in range(len(softwareDirPatterns)):
    if path.startswith(softwareDirPatterns[i]):
      return path.replace(softwareDirs[i], '').split('/')[0]

  # Search the list with application names
  for method, pattern, app in mappings:
    if method == 1:
      if pattern in path:
        return app
    elif method == 2:
      if path.startswith(pattern):
        return app
    elif method == 3:
      if path.endswith(pattern):
        return app
    elif method == 4:
      if fnmatch(path, pattern):
        return app
    else: # method == 5
      if path == pattern:
        return app

  return "Unknown"

# ******************************************************************************

