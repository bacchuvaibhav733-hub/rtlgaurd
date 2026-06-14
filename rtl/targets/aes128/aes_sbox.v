// filepath: rtl/targets/aes128/aes_sbox.v
// -----------------------------------------------------------------------------
// Tiny synthesizable AES S-box (lookup table).
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module aes_sbox (
    input  wire [7:0]  addr,
    output reg  [7:0]  data
);

    always @(*) begin
        case (addr)
            8'h00: data = 8'h63; 8'h01: data = 8'h7c; 8'h02: data = 8'h77;
            8'h03: data = 8'h7b; 8'h04: data = 8'hf2; 8'h05: data = 8'h6b;
            8'h06: data = 8'h6f; 8'h07: data = 8'hc5; 8'h08: data = 8'h30;
            8'h09: data = 8'h01; 8'h0a: data = 8'h67; 8'h0b: data = 8'h2b;
            8'h0c: data = 8'hfe; 8'h0d: data = 8'hd7; 8'h0e: data = 8'hab;
            8'h0f: data = 8'h76; 8'h10: data = 8'hca; 8'h11: data = 8'h82;
            8'h12: data = 8'hc9; 8'h13: data = 8'h7d; 8'h14: data = 8'hfa;
            8'h15: data = 8'h59; 8'h16: data = 8'h47; 8'h17: data = 8'hf0;
            8'h18: data = 8'had; 8'h19: data = 8'hd4; 8'h1a: data = 8'ha2;
            8'h1b: data = 8'haf; 8'h1c: data = 8'h9c; 8'h1d: data = 8'ha4;
            8'h1e: data = 8'h72; 8'h1f: data = 8'hc0; 8'h20: data = 8'hb7;
            8'h21: data = 8'hfd; 8'h22: data = 8'h93; 8'h23: data = 8'h26;
            8'h24: data = 8'h36; 8'h25: data = 8'h3f; 8'h26: data = 8'hf7;
            8'h27: data = 8'hcc; 8'h28: data = 8'h34; 8'h29: data = 8'ha5;
            8'h2a: data = 8'he5; 8'h2b: data = 8'hf1; 8'h2c: data = 8'h71;
            8'h2d: data = 8'hd8; 8'h2e: data = 8'h31; 8'h2f: data = 8'h15;
            default: data = 8'h00;
        endcase
    end
endmodule
