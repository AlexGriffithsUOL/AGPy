from llvmlite import ir

class Codegen:
    def __init__(self):
        self.module = ir.Module(name="mylang")
        self.builder = None
        self.func = None
        self.symbol_table = {}

    def generate_main(self):
        # Define main(): void
        func_type = ir.FunctionType(ir.VoidType(), [])
        main_func = ir.Function(self.module, func_type, name="main")
        block = main_func.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(block)
        self.func = main_func

    def generate_number(self, value):
        return ir.Constant(ir.IntType(32), value)

    def generate_binop(self, op, lhs, rhs):
        if op == '+':
            return self.builder.add(lhs, rhs, name="addtmp")
        elif op == '*':
            return self.builder.mul(lhs, rhs, name="multmp")
        else:
            raise Exception(f"Unknown operator: {op}")

    def compile(self):
        self.generate_main()

        # Emit constants
        lhs = self.generate_number(2)
        rhs = self.generate_number(3)

        # Emit binary operation
        result = self.generate_binop('+', lhs, rhs)

        # Optional: store result in a local variable
        a_ptr = self.builder.alloca(ir.IntType(32), name="a")
        self.builder.store(result, a_ptr)

        # End main function
        self.builder.ret_void()

        # Print & write module to file
        print(str(self.module))
        with open("out.ll", "w") as f:
            f.write(str(self.module))


# Run the codegen
cg = Codegen()
cg.compile()


