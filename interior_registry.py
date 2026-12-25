from interior_manager import Interior

def register_interiors(manager,porch=(0.,0.)):
    manager.register('yk_home',Interior("YK's home",porch,size=(14.,10.),spawn=(-1.,2.92),
        exit=(-4.,-4.22),exit_label="Climb through open window",home=True))
