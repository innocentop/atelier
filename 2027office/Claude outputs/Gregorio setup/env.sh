V=${GREG:-6.2.0}; G=$HOME/greg
export GREG=$V TEXMFVAR=$G/var-$V TEXMFCONFIG=$G/cfg TEXMFHOME=$G/tm-$V TEXMFDIST=$G/dist TEXMFLOCAL=$G/nolocal TEXMFSYSVAR=$G/var-$V TEXMFSYSCONFIG=$G/cfg
export TEXMFCNF=$G/dist/web2c: TEXMF="{$G/tm-$V,$G/var-$V,!!$G/dist}" TEXMFDBS=$G/dist
export TEXFORMATS=$G/var-$V/web2c: OSFONTDIR=$HOME/mnt/Fonts: TEXMFCACHE=$G/var-$V
export PATH=$G/bin-$V:$PATH shell_escape=t openout_any=a openin_any=a
