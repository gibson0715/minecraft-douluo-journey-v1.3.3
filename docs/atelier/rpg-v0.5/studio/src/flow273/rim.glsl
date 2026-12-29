    if(ribbons.y>0. && mode==12){
      float window=fract(glyph.x*.125*ribbons.y);
      float head=ribbons.x;
      float light=exp2(-96.*abs(window-head));
      float wake=smoothstep(head-.008,head+.018,window);
      a*=mix(1.,wake,smoothstep(0.,.021,head));
      a*=1.-smoothstep(.984,1.,head);
      rgb=mix(rgb,tip,.49*ribbons.z*hoop);
      rgb+=tip*(.56*ribbons.z+.14)*light;
    }