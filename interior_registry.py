from interior_manager import Interior, Passage

def register_interiors(manager,porch=(0.,0.)):
    manager.register('yk_home',Interior("YK's home",porch,size=(14.,10.),spawn=(-1.,2.92),
        exit=(-4.,-4.22),exit_label="Climb through open window",home=True,
        passage=Passage(outside=(1.36,-2.02),sill=(-1.18,-2.02),
                        inside=(-4.,-4.56),landing=(-4.,-2.70),
                        via=((1.36,-.52),))))
